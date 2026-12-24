package edu.whimc.overworld_agent.llm.context;

import edu.whimc.overworld_agent.llm.context.LearnerActivityContextProvider.QueryOptions;
import edu.whimc.overworld_agent.llm.context.LearnerActivitySnapshot.ProgressScore;
import edu.whimc.overworld_agent.llm.context.LearnerActivitySnapshot.ScienceToolRow;
import org.bukkit.configuration.file.YamlConfiguration;
import org.junit.Test;

import java.util.List;

import static org.junit.Assert.*;

public class LearnerActivityContextProviderTest {
    private static final long NOW = 1_700_000_000_000L;

    @Test public void scienceWindowDefaultsToOneDayAndHonorsOverrides() {
        var cfg = new YamlConfiguration();
        assertEquals(NOW - 86_400_000L, QueryOptions.fromConfig(cfg).scienceToolsSince(NOW));
        cfg.set("llm.activity-context.science-tools-lookback-ms", 90_000L);
        assertEquals(NOW - 90_000L, QueryOptions.fromConfig(cfg).scienceToolsSince(NOW));
        cfg.set("llm.activity-context.science-tools-lookback-ms", 0L);
        assertEquals(0L, QueryOptions.fromConfig(cfg).scienceToolsSince(NOW));
    }

    @Test public void savedProgressIsSeparateFromCurrentMeasurements() {
        var scores = new ProgressScore(0, 0, 1, 0, 0, 1, NOW - 7_200_000L);
        var reading = new ScienceToolRow("temperature", "cold", "Mars", 1, 2, 3, NOW - 300_000L);
        var snapshot = new LearnerActivitySnapshot(scores, null, List.of(), List.of(), List.of(reading));
        String prompt = LearnerActivityContextProvider.formatForPrompt(snapshot, null, NOW);
        assertTrue(prompt.contains("scored session started 2 h ago"));
        assertTrue(prompt.contains("saved scores exclude activity after the assessment"));
        assertTrue(prompt.contains("[temperature] cold @ Mars (1, 2, 3), 5 min ago"));
        assertFalse(prompt.contains("Progress (latest)"));
    }

    @Test public void missingTimesAndEmptyListsNeverImplyFreshActivity() {
        var scores = new ProgressScore(1, 1, 1, 1, 1, 1, 0);
        var snapshot = new LearnerActivitySnapshot(scores, null, List.of(), List.of(), List.of());
        String prompt = LearnerActivityContextProvider.formatForPrompt(snapshot, null, NOW);
        assertTrue(prompt.contains("saved session scores"));
        assertFalse(prompt.contains("Your recent science measurements"));
        assertEquals("", LearnerActivityContextProvider.ageSuffix(NOW + 61_000L, NOW));
    }
}
