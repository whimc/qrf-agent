package edu.whimc.overworld_agent.dialoguetemplate;

import com.google.gson.JsonParser;
import edu.whimc.overworld_agent.llm.research.AgentChatResearchLogger;
import org.junit.Test;

import java.util.List;

import static edu.whimc.overworld_agent.dialoguetemplate.JourneyLlmBridgeTest.*;
import static org.junit.Assert.*;

public class JourneyDispatchTest {
    private static final String ASK = "Take me to the Wind Turbine";

    @Test public void routingPrecedesLocalToolSelectionForRequestsAndScenes() {
        // The bundled classifier assigns the first phrase to airflow with high confidence.
        // These turn kinds are decided before any predicted science command can run.
        assertEquals(JourneyLlmBridge.TurnKind.DIRECTIONS, JourneyLlmBridge.kind(false, ASK));
        assertEquals(JourneyLlmBridge.TurnKind.SCENE, JourneyLlmBridge.kind(true, ASK));
        assertEquals(JourneyLlmBridge.TurnKind.DISCUSSION,
                JourneyLlmBridge.kind(false, "What powers the wind turbine?"));
        assertEquals(JourneyLlmBridge.TurnKind.DISCUSSION, JourneyLlmBridge.kind(false, "no"));
    }

    @Test public void sceneActionsAreDisabledEvenIfTheSceneTextLooksLikeARequest() {
        assertTrue(JourneyLlmBridge.route(true, ASK, TURBINE, CATALOG).isEmpty());
        assertTrue(JourneyLlmBridge.route(true, ASK, null, CATALOG).isEmpty());
    }

    @Test public void modelCannotOverrideARefusalOrSelectAnUnrequestedPlace() {
        for (String text : List.of("no", "ok", "hi", "Is the Wind Turbine running?")) {
            assertTrue(JourneyLlmBridge.route(false, text, TURBINE, CATALOG).isEmpty());
        }
        assertTrue(JourneyLlmBridge.route(false, ASK, COAST, CATALOG).isEmpty());
        assertTrue(JourneyLlmBridge.route(false, ASK, "unknown", CATALOG).isEmpty());
        assertTrue(JourneyLlmBridge.route(false, ASK, TURBINE, List.of()).isEmpty());
    }

    @Test public void acceptedDirectiveIsHiddenAndAttributableToTheTurn() {
        var parsed = JourneyLlmBridge.parseLlmReply("Let’s check.\nJOURNEY:POI-WIND_TURBINE");
        assertEquals("Let’s check.", parsed.displayText());
        var selected = JourneyLlmBridge.route(false, ASK, parsed.journeyNameId(), CATALOG).orElseThrow();
        assertEquals("directive", selected.source());
        assertEquals("Wind Turbine", selected.label());
        assertEquals(TURBINE, selected.nameId());
        assertEvent(selected);
    }

    @Test public void matchingWithoutADirectiveHasADifferentSource() {
        var selected = JourneyLlmBridge.route(false, ASK, null, CATALOG).orElseThrow();
        assertEquals("text_match", selected.source());
        assertEvent(selected);
        assertTrue(JourneyLlmBridge.parseLlmReply("JOURNEY:poi-wind_turbine").displayText().isEmpty());
    }

    private static void assertEvent(JourneyNavigationHelper.Request request) {
        var event = AgentChatResearchLogger.journeyDispatchEvent("test-turn", 123, request.source(), request.nameId());
        assertEquals("test-turn", event.turnId());
        assertEquals(123, event.time());
        assertEquals("journey_dispatch", event.eventType());
        var payload = JsonParser.parseString(event.eventPayload()).getAsJsonObject();
        assertEquals(request.source(), payload.get("source").getAsString());
        assertEquals(TURBINE, payload.get("destination_id").getAsString());
        assertEquals(2, payload.size());
    }
}
