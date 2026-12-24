package edu.whimc.overworld_agent.dialoguetemplate;

import edu.whimc.overworld_agent.dialoguetemplate.JourneyGuidanceCatalog.Destination;
import org.junit.Test;

import java.util.List;

import static org.junit.Assert.*;

public class JourneyLlmBridgeTest {
    static final String TURBINE = "poi-wind_turbine";
    static final String COAST = "poi-stripped_northern_coast";
    static final List<Destination> CATALOG = List.of(
            new Destination(TURBINE, "Wind Turbine"),
            new Destination(COAST, "Stripped Northern Coast"));

    @Test public void sceneSnapshotWithNearbyNamesCannotSelectADestination() {
        assertTrue(JourneyLlmBridge.matchDestination(
                "Look at this! Make a science comment. Nearby destinations: Wind Turbine, Stripped Northern Coast.",
                CATALOG).isEmpty());
    }

    @Test public void shortRepliesAndRefusalsNeverSelectADestination() {
        for (String message : List.of("no", "ok", "hi", "No thanks", "no wind turbine", "don't take me to Wind Turbine")) {
            assertTrue(message, JourneyLlmBridge.matchDestination(message, CATALOG).isEmpty());
        }
    }

    @Test public void discussingAPlaceOrMentioningTwoPlacesIsNotARouteRequest() {
        for (String message : List.of("Wind Turbine", "What powers the wind turbine?",
                "Take me to the wind", "Take me to Wind Turbines", "Take me to Wind Turbine or Stripped Northern Coast")) {
            assertTrue(message, JourneyLlmBridge.matchDestination(message, CATALOG).isEmpty());
        }
    }

    @Test public void explicitPlayerRequestsWorkForLabelsAndPublicIds() {
        for (String message : List.of("take me to the wind turbine", "Please lead us to Wind Turbine!",
                "Can you show me the way to the WIND TURBINE?", "How can I get to Wind Turbine?",
                "Guide me to poi-wind_turbine please.")) {
            assertEquals(message, TURBINE, JourneyLlmBridge.matchDestination(message, CATALOG).orElse(null));
        }
    }

    @Test public void ambiguousLabelsCannotDispatchByCatalogOrder() {
        Destination other = new Destination("poi-wind_2", "Wind Turbine");
        assertTrue(JourneyLlmBridge.matchDestination("Take me to Wind Turbine", List.of(CATALOG.getFirst(), other)).isEmpty());
        assertEquals(TURBINE, JourneyLlmBridge.matchDestination("Guide me to poi-wind_turbine",
                List.of(other, CATALOG.getFirst())).orElse(null));
    }

    @Test public void systemPromptDescribesOnlyActualPathfindingCapabilities() {
        String prompt = JourneyLlmBridge.appendDestinationContext("Science", CATALOG, 1);
        assertTrue(prompt.contains("path search"));
        assertTrue(prompt.contains("trail to follow"));
        assertTrue(prompt.contains("cannot teleport"));
        assertTrue(prompt.contains("clickable links"));
        assertTrue(prompt.contains("Never promise arrival"));
        assertTrue(prompt.contains(COAST));
        assertFalse(prompt.contains(TURBINE));
    }
}
