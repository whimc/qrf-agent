package edu.whimc.overworld_agent.dialoguetemplate;

import org.junit.Test;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CancellationException;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.logging.Logger;

import static edu.whimc.overworld_agent.dialoguetemplate.JourneyNavigationHelper.*;
import static org.junit.Assert.*;

public class JourneyNavigationHelperTest {
    public record SessionResult(Object state) {}
    public record ApiResult(Object status) {}

    enum InternalState {
        STOPPED_SUCCESSFUL, STOPPED_FAILED, STOPPED_CANCELED, STOPPED_ERROR;

        @Override public String toString() {
            return "custom display";
        }
    }

    @Test public void matchesTerminalSessionStatesByEnumNameOrExactDisplayText() {
        assertEquals(Outcome.SUCCESS, outcome(new SessionResult(InternalState.STOPPED_SUCCESSFUL), null));
        assertEquals(Outcome.FAILED, outcome(new SessionResult(InternalState.STOPPED_FAILED), null));
        assertEquals(Outcome.CANCELED, outcome(new SessionResult(InternalState.STOPPED_CANCELED), null));
        assertEquals(Outcome.ERROR, outcome(new SessionResult(InternalState.STOPPED_ERROR), null));
        assertEquals(Outcome.SUCCESS, outcome(new SessionResult("stopped (successful)"), null));
        assertEquals(Outcome.FAILED, outcome(new SessionResult("Stopped (Failed)"), null));
        assertEquals(Outcome.CANCELED, outcome(new SessionResult("stopped (canceled)"), null));
        assertEquals(Outcome.UNKNOWN, outcome(new SessionResult("stopping (failed)"), null));
        assertEquals(Outcome.UNKNOWN, outcome(new SessionResult("UNSUCCESSFUL"), null));
    }

    @Test public void supportsPublicSearchApiAndKeepsCanceledSearchesOutOfFailureCounts() {
        assertEquals(Outcome.SUCCESS, outcome(new ApiResult("SUCCESS"), null));
        assertEquals(Outcome.FAILED, outcome(new ApiResult("FAILED"), null));
        assertEquals(Outcome.CANCELED, outcome(new ApiResult("CANCELED"), null));
        assertEquals(Outcome.ERROR, outcome(new ApiResult("ERROR"), null));
        assertEquals(Outcome.CANCELED, outcome(null, null));
        assertEquals(Outcome.CANCELED, outcome(null, new CompletionException(new CancellationException())));
        assertEquals(Outcome.ERROR, outcome(null, new IllegalStateException()));
        assertEquals(Outcome.UNKNOWN, outcome(new Object(), null));
    }

    @Test public void onlyFailedRequestedSearchesGiveANamedNextStep() {
        for (String source : List.of("directive", "menu", "text_match")) {
            var request = new Request("poi-lab", "Wind Lab", source);
            for (Outcome status : Outcome.values()) {
                String hint = request.recovery(status);
                if (status == Outcome.FAILED) {
                    assertTrue(hint.contains("Wind Lab"));
                    assertTrue(hint.contains("another place"));
                } else {
                    assertNull(hint);
                }
            }
        }
        assertNull(new Request("poi-lab", null, "api").recovery(Outcome.FAILED));
        assertTrue(new Request("poi-lab", " ", "menu").recovery(Outcome.FAILED).contains("poi-lab"));
    }

    @Test public void completionRecordsTheTriggerDestinationAndActualOutcomeOnce() {
        var messages = new ArrayList<String>();
        Logger logger = Logger.getAnonymousLogger();
        logger.setUseParentHandlers(false);
        logger.setFilter(record -> messages.add(record.getMessage()));
        var search = new CompletableFuture<SessionResult>();
        var results = new ArrayList<Outcome>();
        watch(search, new Request("poi-lab", "Wind Lab", "directive"), logger, results::add);
        assertTrue(messages.isEmpty());
        search.complete(new SessionResult("stopped (successful)"));
        search.complete(new SessionResult("stopped (failed)"));
        assertEquals(List.of(Outcome.SUCCESS), results);
        assertEquals(1, messages.size());
        assertTrue(messages.getFirst().contains("source=directive destination_id=poi-lab"));
        assertTrue(messages.getFirst().contains("outcome=SUCCESS"));
    }

    @Test public void supersededRequestCannotConsumeNewerRequestEvenWithIdenticalDetails() {
        var previous = new Request("poi-lab", "Wind Lab", "menu");
        var current = new Request("poi-lab", "Wind Lab", "menu");
        var id = new UUID(0, 1);
        var pending = new HashMap<UUID, Request>();
        pending.put(id, current);
        assertFalse(takeCurrent(pending, id, previous));
        assertTrue(takeCurrent(pending, id, current));
        assertFalse(takeCurrent(pending, id, current));
        assertTrue(pending.isEmpty());
    }
}
