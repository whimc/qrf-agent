package edu.whimc.overworld_agent.dialoguetemplate;

import net.md_5.bungee.api.chat.ClickEvent;
import net.md_5.bungee.api.chat.TextComponent;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerChangedWorldEvent;
import org.bukkit.event.player.PlayerCommandPreprocessEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.plugin.Plugin;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;

/** Menu callbacks are single use and belong to the player who received the line. */
public class SpigotCallback implements Listener {

    private static final String COMMAND = "/oacallback";
    private final Map<UUID, Map<UUID, Consumer<Player>>> callbacks = new HashMap<>();

    public SpigotCallback(Plugin plugin) {
        plugin.getServer().getPluginManager().registerEvents(this, plugin);
    }

    @EventHandler
    public void command(PlayerCommandPreprocessEvent event) {
        String[] args = event.getMessage().split("\\s+");
        if (args.length == 0 || !COMMAND.equalsIgnoreCase(args[0])) return;
        event.setCancelled(true);

        Player player = event.getPlayer();
        Consumer<Player> callback = args.length == 2 ? take(player.getUniqueId(), args[1]) : null;
        if (callback == null) {
            player.sendMessage("That option has expired. Open the agent menu again to choose a new option.");
            return;
        }
        callback.accept(player);
    }

    private Consumer<Player> take(UUID player, String id) {
        Map<UUID, Consumer<Player>> menu = callbacks.get(player);
        if (menu == null) return null;
        try {
            Consumer<Player> callback = menu.remove(UUID.fromString(id));
            if (menu.isEmpty()) callbacks.remove(player);
            return callback;
        } catch (IllegalArgumentException malformedId) {
            return null;
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent event) {
        clearCallbacks(event.getPlayer());
    }

    @EventHandler
    public void onWorldChange(PlayerChangedWorldEvent event) {
        clearCallbacks(event.getPlayer());
    }

    public void clearCallbacks(Player player) {
        callbacks.remove(player.getUniqueId());
    }

    public void createCommand(UUID playerUUID, TextComponent text, Consumer<Player> consumer) {
        UUID callbackUUID = UUID.randomUUID();
        callbacks.computeIfAbsent(playerUUID, ignored -> new HashMap<>()).put(callbackUUID, consumer);
        text.setClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, COMMAND + " " + callbackUUID));
    }
}
