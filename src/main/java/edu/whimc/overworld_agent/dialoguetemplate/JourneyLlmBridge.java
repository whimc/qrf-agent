package edu.whimc.overworld_agent.dialoguetemplate;

import org.apache.commons.lang3.StringUtils;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Lets the optional LLM trigger Journey navigation via a structured {@code JOURNEY:name_id}
 * directive (own line or trailing) after an explicit player request for a listed destination.
 */
public final class JourneyLlmBridge {

    /** Own line: {@code JOURNEY:poi-foo} */
    private static final Pattern JOURNEY_LINE = Pattern.compile(
            "(?im)^\\s*JOURNEY\\s*:\\s*(\\S+)\\s*$");

    /**
     * Inline / trailing forms models often emit under short-reply constraints, e.g.
     * {@code ... visit the museum. Journey:poi-museum_of_mynoa}
     */
    private static final Pattern JOURNEY_INLINE = Pattern.compile(
            "(?i)(?:^|[\\s.!?])JOURNEY\\s*:\\s*([A-Za-z0-9_.:/-]+)\\s*$");

    public record ParsedReply(String displayText, String journeyNameId) {}

    /** Only the current player message can authorize a route. Scene snapshots never qualify. */
    private static final Pattern REQUEST = Pattern.compile(
            "^(?:please )?(?:(?:can|could|would|will) you )?(?:please )?"
            + "(?:(?:take|lead|guide|bring|direct|navigate|walk) (?:me |us )?to"
            + "|show (?:me|us) (?:the )?(?:way|route|path|trail|directions) to"
            + "|(?:get |find )?(?:a |the )?(?:route|path|trail|directions) to"
            + "|how (?:can|do) (?:i|we) get to) (.+?)$");

    enum TurnKind { SCENE, DIRECTIONS, DISCUSSION }

    static TurnKind kind(boolean scene, String message) {
        if (scene) return TurnKind.SCENE;
        return REQUEST.matcher(normalize(message)).matches() ? TurnKind.DIRECTIONS : TurnKind.DISCUSSION;
    }

    private JourneyLlmBridge() {}

    public static String appendDestinationContext(String systemPrompt,
            List<JourneyGuidanceCatalog.Destination> destinations, int maxDestinations) {
        if (destinations == null || destinations.isEmpty()) {
            return systemPrompt;
        }
        int cap = maxDestinations <= 0 ? 60 : maxDestinations;
        List<JourneyGuidanceCatalog.Destination> sorted = new ArrayList<>(destinations);
        sorted.sort(Comparator.comparing(JourneyGuidanceCatalog.Destination::label, String.CASE_INSENSITIVE_ORDER));
        if (sorted.size() > cap) {
            sorted = sorted.subList(0, cap);
        }

        StringBuilder block = new StringBuilder();
        block.append("\n\n## Navigation (Journey plugin)\n");
        block.append("Journey starts a path search. If a path is found, the player sees a trail to follow. ")
                .append("You cannot teleport players or provide clickable links. Never promise arrival or a successful route. ")
                .append("Let the plugin report the destination and the search result.\n")
                .append("Only when the player explicitly asks for directions to one listed destination, ")
                .append("end your reply with its name_id on a separate final line in this format.\n")
                .append("JOURNEY:<name_id>\n")
                .append("This line is hidden and does not count toward the two-sentence limit. ")
                .append("For questions about a place, refusals and scene comments, omit the line.\n")
                .append("Available destinations (name_id — label)\n");
        for (JourneyGuidanceCatalog.Destination d : sorted) {
            block.append("- ").append(d.jtKey()).append(" — ").append(d.label()).append('\n');
        }
        return (systemPrompt == null ? "" : systemPrompt) + block;
    }

    public static ParsedReply parseLlmReply(String llmText) {
        if (llmText == null || llmText.isBlank()) {
            return new ParsedReply("", null);
        }

        String nameId = null;
        Matcher lineMatcher = JOURNEY_LINE.matcher(llmText);
        while (lineMatcher.find()) {
            nameId = lineMatcher.group(1).toLowerCase(Locale.ROOT);
        }

        String withoutLines = JOURNEY_LINE.matcher(llmText).replaceAll("").trim();

        if (nameId == null) {
            Matcher inlineMatcher = JOURNEY_INLINE.matcher(withoutLines);
            if (inlineMatcher.find()) {
                nameId = inlineMatcher.group(1).toLowerCase(Locale.ROOT);
                // Strip trailing "Journey:id" (and a preceding space/punct if present)
                withoutLines = withoutLines.substring(0, inlineMatcher.start()).replaceAll("[\\s.!?]+$", "").trim();
            }
        }

        if (nameId != null) {
            // Strip accidental wrapping punctuation models sometimes add
            nameId = nameId.replaceAll("^[^a-z0-9]+|[^a-z0-9_.:/-]+$", "");
        }

        return new ParsedReply(withoutLines, StringUtils.isBlank(nameId) ? null : nameId);
    }

    /**
     * Resolve the destination from the current request, independently of the model. A directive
     * may confirm that exact entry. Neither the model nor the classifier can invent a destination.
     */
    static Optional<JourneyNavigationHelper.Request> route(boolean scene, String message, String directive,
            List<JourneyGuidanceCatalog.Destination> destinations) {
        if (scene) return Optional.empty();
        return requestedDestination(message, destinations)
                .filter(d -> directive == null || d.jtKey().equalsIgnoreCase(directive))
                .map(d -> new JourneyNavigationHelper.Request(d.jtKey(), d.label(),
                        directive == null ? "text_match" : "directive"));
    }

    public static Optional<String> matchDestination(String text, List<JourneyGuidanceCatalog.Destination> destinations) {
        return requestedDestination(text, destinations).map(JourneyGuidanceCatalog.Destination::jtKey);
    }

    private static Optional<JourneyGuidanceCatalog.Destination> requestedDestination(String text,
            List<JourneyGuidanceCatalog.Destination> destinations) {
        if (destinations == null || destinations.isEmpty()) return Optional.empty();
        Matcher request = REQUEST.matcher(normalize(text));
        if (!request.matches()) return Optional.empty();
        String target = request.group(1).replaceFirst(" please$", "").replaceFirst("^the ", "");
        if (target.length() < 3) return Optional.empty();
        JourneyGuidanceCatalog.Destination matched = null;
        for (var d : destinations) {
            if (StringUtils.isBlank(d.jtKey())) continue;
            String label = normalize(d.label()).replaceFirst("^the ", "");
            if (!target.equals(label) && !target.equals(normalize(d.jtKey()))
                    && !target.equals(normalize(stripScopePrefix(d.jtKey())))) continue;
            // A duplicate label can identify different waypoints. Never choose by iteration order.
            if (matched != null && !matched.jtKey().equalsIgnoreCase(d.jtKey())) return Optional.empty();
            matched = d;
        }
        return Optional.ofNullable(matched);
    }

    private static String stripScopePrefix(String jtKey) {
        if (jtKey == null) {
            return "";
        }
        String k = jtKey.toLowerCase(Locale.ROOT);
        if (k.startsWith("poi-") || k.startsWith("npc-")) {
            return k.substring(4);
        }
        return k;
    }

    private static String normalize(String text) {
        if (text == null) {
            return "";
        }
        return text.toLowerCase(Locale.ROOT).replaceAll("[^\\p{L}\\p{N}]+", " ").trim();
    }

    public static List<JourneyGuidanceCatalog.Destination> fromWaypointChoices(
            Iterable<? extends JourneyWaypointChoiceView> choices) {
        List<JourneyGuidanceCatalog.Destination> out = new ArrayList<>();
        if (choices == null) {
            return out;
        }
        for (JourneyWaypointChoiceView c : choices) {
            if (c != null && c.jtKey() != null && !c.jtKey().isBlank()) {
                out.add(new JourneyGuidanceCatalog.Destination(c.jtKey(), c.label()));
            }
        }
        return out;
    }

    /** Minimal view so {@link Dialogue}'s private waypoint type can be passed without exposing it. */
    public interface JourneyWaypointChoiceView {
        String jtKey();
        String label();
    }
}
