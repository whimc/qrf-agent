package edu.whimc.overworld_agent.dialoguetemplate;

import net.md_5.bungee.api.chat.TextComponent;
import org.bukkit.Server;
import org.bukkit.World;
import org.bukkit.entity.Player;
import org.bukkit.event.player.PlayerChangedWorldEvent;
import org.bukkit.event.player.PlayerCommandPreprocessEvent;
import org.bukkit.plugin.Plugin;
import org.bukkit.plugin.PluginManager;
import org.junit.Test;

import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.function.BiFunction;

import static org.junit.Assert.*;

/** Exercise the registered handlers without a server, a database or a model. */
public class ChatLifecycleTest {
    private final PluginManager registrar = stub(PluginManager.class, (method, args) -> null);
    private final Server server = stub(Server.class, (method, args) -> registrar);
    private final Plugin plugin = stub(Plugin.class, (method, args) -> server);
    private final List<String> notices = new ArrayList<>();
    private World world = world(1);
    private final Player owner = player(1);

    private static <T> T stub(Class<T> type, BiFunction<String, Object[], Object> call) {
        return type.cast(Proxy.newProxyInstance(type.getClassLoader(), new Class<?>[]{type},
                (instance, method, args) -> call.apply(method.getName(), args)));
    }

    private static World world(long id) {
        return stub(World.class, (method, args) -> new UUID(0, id));
    }

    private Player player(long id) {
        return stub(Player.class, (method, args) -> switch (method) {
            case "getUniqueId" -> new UUID(0, id);
            case "getWorld" -> world;
            case "isOnline" -> true;
            case "sendMessage" -> {
                notices.add((String) args[0]);
                yield null;
            }
            default -> throw new AssertionError(method);
        });
    }

    @Test public void worldChangeAndReturnInvalidateBothHistoryAndPendingReplies() {
        var inputs = new ChatTextInputFactory(plugin);
        inputs.openSession(owner, List.of(), text -> fail("world change should not submit text"));
        var first = inputs.currentVisit(owner);
        first.remember("original question", "old place", 1000L);
        first.setWaiting(true);
        assertTrue(inputs.isCurrentVisit(owner, first));
        assertTrue(first.withHistory("here?", 1100L).contains("old place"));

        World original = world;
        world = world(2);
        inputs.onWorldChange(new PlayerChangedWorldEvent(owner, original));
        var second = inputs.currentVisit(owner);
        assertFalse(inputs.isCurrentVisit(owner, first));
        assertFalse(second.isWaiting());
        assertEquals("here?", second.withHistory("here?", 1200L));
        second.remember("second question", "other place", 1300L);

        World other = world;
        world = original;
        inputs.onWorldChange(new PlayerChangedWorldEvent(owner, other));
        var returned = inputs.currentVisit(owner);
        assertTrue(inputs.isCurrentVisit(owner, returned));
        assertFalse(inputs.isCurrentVisit(owner, first));
        assertFalse(inputs.isCurrentVisit(owner, second));
        assertEquals("here?", returned.withHistory("here?", 1400L));
    }

    @Test public void memoryHasFiveCompleteTurnsAndExpiresEachAfterFiveMinutes() {
        var history = new ChatHistory(world.getUID());
        for (int i = 0; i < 6; i++) history.remember("q" + i, "a" + i, i * 1000L);
        String prompt = history.withHistory("q6", 6000L);
        assertFalse(prompt.contains("q0"));
        assertFalse(prompt.contains("a0"));
        assertTrue(prompt.contains("User: q1\nAssistant: a1\n"));
        assertTrue(prompt.endsWith("Current player message:\nq6"));
        assertTrue(history.withHistory("next", 301000L).contains("q1"));
        assertFalse(history.withHistory("next", 301001L).contains("q1"));
        assertTrue(history.withHistory("next", 301001L).contains("q2"));
        assertEquals("next", history.withHistory("next", 305001L));
    }

    @Test public void expiredAndRepeatedClicksExplainRecoveryWithoutRepeatingTheAction() {
        var menu = new SpigotCallback(plugin);
        var accepted = new ArrayList<Player>();
        String command = option(menu, accepted);
        click(menu, owner, command);
        assertTrue(notices.isEmpty());
        click(menu, owner, command);
        String withdrawn = option(menu, accepted);
        menu.clearCallbacks(owner);
        click(menu, owner, withdrawn);
        assertEquals(1, accepted.size());
        assertSame(owner, accepted.getFirst());
        assertEquals(2, notices.size());
        assertTrue(notices.stream().allMatch(s -> s.contains("expired") && s.contains("menu")));
    }

    @Test public void wrongPlayerAndMalformedIdCannotConsumeAnotherPlayersOption() {
        var menu = new SpigotCallback(plugin);
        var accepted = new ArrayList<Player>();
        String command = option(menu, accepted);
        click(menu, player(2), command);
        click(menu, owner, "/oacallback invalid-id-for-this-test");
        assertTrue(accepted.isEmpty());
        assertEquals(2, notices.size());
        click(menu, owner, command);
        assertEquals(1, accepted.size());
        assertSame(owner, accepted.getFirst());
    }

    private String option(SpigotCallback menu, List<Player> accepted) {
        TextComponent option = new TextComponent("Choose");
        menu.createCommand(owner.getUniqueId(), option, accepted::add);
        return option.getClickEvent().getValue();
    }

    private void click(SpigotCallback menu, Player player, String command) {
        var event = new PlayerCommandPreprocessEvent(player, command, Set.of());
        menu.command(event);
        assertTrue(event.isCancelled());
    }
}
