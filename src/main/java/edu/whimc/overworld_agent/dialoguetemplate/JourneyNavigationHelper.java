package edu.whimc.overworld_agent.dialoguetemplate;

import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;

import java.lang.reflect.Array;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.WeakHashMap;
import java.util.concurrent.CancellationException;
import java.util.concurrent.CompletionException;
import java.util.concurrent.CompletionStage;
import java.util.function.Consumer;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * Starts Journey navigation the same way {@code /journey server waypoint} does internally.
 * Uses {@code SearchManager.launchIngameSearch} with player flag preferences so trails render.
 */
public final class JourneyNavigationHelper {

    private JourneyNavigationHelper() {}

    // Access only on the Bukkit thread. A queued search can supersede one already running.
    private static final Map<UUID, Request> PENDING = new WeakHashMap<>();

    static void supersede(UUID id) {
        PENDING.remove(id);
    }

    record Request(String nameId, String label, String source) {
        Request {
            if (label == null || label.isBlank()) label = nameId;
        }

        String context() {
            return "[OverworldAgent][Journey] source=" + source + " destination_id=" + nameId;
        }

        String recovery(Outcome outcome) {
            if (outcome != Outcome.FAILED || !("menu".equals(source) || "directive".equals(source)
                    || "text_match".equals(source))) return null;
            return "I couldn't find a path to " + label + ". Try choosing another place from the guidance menu.";
        }
    }

    /** Resolve an optional API before invoking it. A thrown launch must never dispatch twice. */
    private record Launch(Method method, Object receiver, Object... arguments) {}

    /** Retained for callers without a player-requested guidance source. */
    public static boolean startNavigationOnMainThread(Player player, String nameId, Logger logger, boolean debugLog) {
        return startNavigationOnMainThread(JavaPlugin.getProvidingPlugin(JourneyNavigationHelper.class),
                player, new Request(nameId, nameId, "api"), logger, debugLog);
    }

    private static boolean startNavigationOnMainThread(JavaPlugin plugin, Player player, Request request,
            Logger logger, boolean debugLog) {
        UUID id = player.getUniqueId();
        supersede(id);
        Object manager = journeyPublicWaypointManager();
        Object cell = manager == null ? null : invokeGetWaypoint(manager, request.nameId());
        if (cell == null) return false;
        Launch launch = prepareIngameSearch(player, cell, logger, debugLog);
        if (launch == null) launch = prepareSearchApi(player, cell, logger, debugLog);
        if (launch == null) return false;

        Object future;
        try {
            future = launch.method().invoke(launch.receiver(), launch.arguments());
        } catch (IllegalAccessException | IllegalArgumentException unavailable) {
            return false; // The target method was never entered.
        } catch (InvocationTargetException error) {
            logger.warning(request.context() + " launch error=" + error.getCause().getClass().getSimpleName());
            player.sendMessage("I couldn't start a search for " + request.label() + ".");
            return true; // Journey may have started a search before throwing.
        }

        if (future == null) {
            logger.warning(request.context() + " no search handle");
            return true; // No confirmation of acceptance. Avoid issuing the same search again.
        }
        logger.info(request.context() + " started via=" + launch.method().getName());
        player.sendMessage("Searching for a path to " + request.label() + "…");
        if (future instanceof CompletionStage<?> stage) {
            PENDING.put(id, request);
            var world = player.getWorld();
            watch(stage, request, logger, outcome -> {
                if (!plugin.isEnabled()) return;
                Bukkit.getScheduler().runTask(plugin, () -> {
                    if (!takeCurrent(PENDING, id, request)) return;
                    String hint = request.recovery(outcome);
                    if (hint != null && player.isOnline() && Bukkit.getPlayer(id) == player && player.getWorld() == world) {
                        player.sendMessage(hint);
                    }
                });
            });
        } else {
            logger.warning(request.context() + " completion unavailable");
        }
        return true;
    }

    // Identity matters even if a player requests the very same destination twice.
    static boolean takeCurrent(Map<UUID, Request> requests, UUID id, Request request) {
        if (requests.get(id) != request) return false;
        requests.remove(id);
        return true;
    }

    public static void scheduleNavigation(JavaPlugin plugin, Player player, String nameId, Logger logger,
            boolean debugLog, Runnable onUnavailable) {
        scheduleNavigation(plugin, player, nameId, nameId, "api", logger, debugLog, onUnavailable);
    }

    public static void scheduleNavigation(JavaPlugin plugin, Player player, String nameId, String displayName,
            String source, Logger logger, boolean debugLog, Runnable onUnavailable) {
        Request request = new Request(nameId, displayName, source);
        Runnable start = () -> {
            if (!player.isOnline()) return;
            if (!startNavigationOnMainThread(plugin, player, request, logger, debugLog)) onUnavailable.run();
        };
        if (Bukkit.isPrimaryThread()) start.run();
        else Bukkit.getScheduler().runTask(plugin, start);
    }

    /**
     * Mirrors {@code JourneyExecutor.destinationSearch}: player caller, flag preferences, ingame launch.
     */
    private static Launch prepareIngameSearch(Player player, Object destinationCell, Logger logger,
            boolean debugLog) {
        try {
            Class<?> journeyClass = Class.forName("net.whimxiqal.journey.Journey");
            Object journey = journeyClass.getMethod("get").invoke(null);
            Object proxy = journey.getClass().getMethod("proxy").invoke(journey);
            Object platform = proxy.getClass().getMethod("platform").invoke(proxy);

            Object journeyPlayerOpt = platform.getClass()
                    .getMethod("onlinePlayer", UUID.class)
                    .invoke(platform, player.getUniqueId());
            if (!optionalPresent(journeyPlayerOpt)) {
                return null;
            }
            Object journeyPlayer = optionalValue(journeyPlayerOpt);

            Object startOpt = platform.getClass()
                    .getMethod("entityCellLocation", UUID.class)
                    .invoke(platform, player.getUniqueId());
            if (!optionalPresent(startOpt)) {
                logger.warning("[OverworldAgent][Journey] entityCellLocation empty");
                return null;
            }
            Object startCell = optionalValue(startOpt);

            Class<?> journeyPlayerClass = Class.forName("net.whimxiqal.journey.JourneyPlayer");
            Class<?> cellClass = Class.forName("net.whimxiqal.journey.Cell");
            Class<?> sessionClass = Class.forName("net.whimxiqal.journey.search.DestinationGoalSearchSession");
            Object session = sessionClass.getConstructor(
                            journeyPlayerClass, cellClass, cellClass, boolean.class, boolean.class)
                    .newInstance(journeyPlayer, startCell, destinationCell, false, true);

            Object searchManager = journey.getClass().getMethod("searchManager").invoke(journey);
            Class<?> flagSetClass = Class.forName("net.whimxiqal.journey.search.flag.FlagSet");
            Object flagPrefs = searchManager.getClass()
                    .getMethod("getFlagPreferences", UUID.class, boolean.class)
                    .invoke(searchManager, player.getUniqueId(), false);
            sessionClass.getMethod("addFlags", flagSetClass).invoke(session, flagPrefs);

            Class<?> searchSessionClass = Class.forName("net.whimxiqal.journey.search.SearchSession");
            Method launch = searchManager.getClass().getMethod("launchIngameSearch", searchSessionClass);
            return new Launch(launch, searchManager, session);
        } catch (Exception ex) {
            if (debugLog) {
                logger.log(Level.FINE, "[OverworldAgent][Journey] launchIngameSearch unavailable", ex);
            }
            return null;
        }
    }

    /** Fallback when launchIngameSearch reflection fails. */
    private static Launch prepareSearchApi(Player player, Object destinationCell, Logger logger, boolean debugLog) {
        try {
            Class<?> provider = Class.forName("net.whimxiqal.journey.JourneyApiProvider");
            Object api = provider.getMethod("get").invoke(null);
            Object searchApi = api.getClass().getMethod("searching").invoke(api);
            Class<?> searchFlagClass = Class.forName("net.whimxiqal.journey.search.SearchFlag");
            Object emptyFlags = Array.newInstance(searchFlagClass, 0);
            Method run = null;
            for (Method candidate : searchApi.getClass().getMethods()) {
                if (!"runPlayerDestinationSearch".equals(candidate.getName()) || candidate.getParameterCount() != 4) {
                    continue;
                }
                Class<?>[] params = candidate.getParameterTypes();
                if (params[0] == UUID.class && params[2] == boolean.class && params[3].isArray()) {
                    run = candidate;
                    break;
                }
            }
            if (run == null) {
                return null;
            }
            return new Launch(run, searchApi, player.getUniqueId(), destinationCell, true, emptyFlags);
        } catch (Exception ex) {
            if (debugLog) {
                logger.fine("[OverworldAgent][Journey] Journey API navigation unavailable: " + ex.getMessage());
            }
            return null;
        }
    }

    enum Outcome { SUCCESS, FAILED, CANCELED, ERROR, UNKNOWN }

    static Outcome outcome(Object result, Throwable error) {
        if (error instanceof CompletionException) error = error.getCause();
        if (error instanceof CancellationException) return Outcome.CANCELED;
        if (error != null) return Outcome.ERROR;
        if (result == null) return Outcome.CANCELED; // A queued search was superseded before it ran.
        try {
            Method accessor;
            try {
                accessor = result.getClass().getMethod("state"); // SearchSession.Result
            } catch (NoSuchMethodException apiResult) {
                accessor = result.getClass().getMethod("status"); // public SearchResult
            }
            Object state = accessor.invoke(result);
            String name = state instanceof Enum<?> value ? value.name() : String.valueOf(state);
            return switch (name.trim().toUpperCase(Locale.ROOT)) {
                case "STOPPED_SUCCESSFUL", "STOPPED (SUCCESSFUL)", "SUCCESS" -> Outcome.SUCCESS;
                case "STOPPED_FAILED", "STOPPED (FAILED)", "FAILED" -> Outcome.FAILED;
                case "STOPPED_CANCELED", "STOPPED (CANCELED)", "CANCELED" -> Outcome.CANCELED;
                case "STOPPED_ERROR", "STOPPED (ERROR)", "ERROR" -> Outcome.ERROR;
                default -> Outcome.UNKNOWN;
            };
        } catch (ReflectiveOperationException ex) {
            return Outcome.UNKNOWN;
        }
    }

    static void watch(CompletionStage<?> stage, Request request, Logger logger, Consumer<Outcome> onComplete) {
        stage.whenComplete((result, error) -> {
            Outcome status = outcome(result, error);
            Level level = switch (status) {
                case SUCCESS, CANCELED -> Level.INFO;
                default -> Level.WARNING;
            };
            logger.log(level, request.context() + " outcome=" + status);
            onComplete.accept(status);
        });
    }

    private static boolean optionalPresent(Object optional) {
        if (optional instanceof java.util.Optional<?> opt) {
            return opt.isPresent();
        }
        try {
            return (boolean) optional.getClass().getMethod("isPresent").invoke(optional);
        } catch (ReflectiveOperationException ex) {
            return false;
        }
    }

    private static Object optionalValue(Object optional) {
        if (optional instanceof java.util.Optional<?> opt) {
            return opt.orElse(null);
        }
        try {
            return optional.getClass().getMethod("get").invoke(optional);
        } catch (ReflectiveOperationException ex) {
            return null;
        }
    }

    private static Object journeyPublicWaypointManager() {
        try {
            Class<?> journeyClass = Class.forName("net.whimxiqal.journey.Journey");
            Object journey = journeyClass.getMethod("get").invoke(null);
            if (journey == null) {
                return null;
            }
            Object proxy = journey.getClass().getMethod("proxy").invoke(journey);
            Object dataManager = proxy.getClass().getMethod("dataManager").invoke(proxy);
            return dataManager.getClass().getMethod("publicWaypointManager").invoke(dataManager);
        } catch (ReflectiveOperationException ignored) {
            return null;
        }
    }

    private static Object invokeGetWaypoint(Object publicWaypointManager, String nameId) {
        try {
            return publicWaypointManager.getClass()
                    .getMethod("getWaypoint", String.class)
                    .invoke(publicWaypointManager, nameId.toLowerCase(Locale.ROOT));
        } catch (ReflectiveOperationException ignored) {
            return null;
        }
    }
}
