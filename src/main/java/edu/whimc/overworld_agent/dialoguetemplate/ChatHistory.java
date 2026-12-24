package edu.whimc.overworld_agent.dialoguetemplate;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.UUID;

/** Short-term prompt memory for one visit to one world. Used on the server thread. */
public final class ChatHistory {
    private static final int MAX_TURNS = 5;
    private static final long MAX_AGE_MS = 5 * 60_000L;

    private record Turn(String user, String assistant, long time) {}

    private final UUID world;
    private final Deque<Turn> turns = new ArrayDeque<>();
    private boolean waiting;

    public ChatHistory(UUID world) {
        this.world = world;
    }

    public boolean inWorld(UUID world) {
        return this.world.equals(world);
    }

    public boolean isWaiting() {
        return waiting;
    }

    public void setWaiting(boolean waiting) {
        this.waiting = waiting;
    }

    public void remember(String user, String assistant, long now) {
        turns.addLast(new Turn(user, assistant, now));
        if (turns.size() > MAX_TURNS) turns.removeFirst();
    }

    public String withHistory(String current, long now) {
        turns.removeIf(turn -> turn.time() < now - MAX_AGE_MS || turn.time() > now);
        if (turns.isEmpty()) return current;
        StringBuilder prompt = new StringBuilder("Recent conversation history:\n");
        for (Turn turn : turns) {
            prompt.append("User: ").append(turn.user()).append('\n');
            prompt.append("Assistant: ").append(turn.assistant()).append('\n');
        }
        return prompt.append("\nCurrent player message:\n").append(current).toString();
    }
}
