package edu.whimc.overworld_agent.utils.sql;

import org.junit.Test;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Proxy;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

import static org.junit.Assert.*;

public class LearnerPositionsTest {
    private static final long SECOND = 1_700_000_000L;
    private static final long MS = 1_000L * SECOND;

    @Test public void keepsWholeSecondAndMillisecondWindowsInclusive() throws SQLException {
        assertEquals(List.of(SECOND + 2, "synthetic", SECOND, SECOND + 2, MS, MS + 2_000L, 20),
                lookup(MS, MS + 2_000L));
    }

    @Test public void excludesWholeSecondsOutsidePartialInterval() throws SQLException {
        assertEquals(List.of(SECOND + 1, "synthetic", SECOND + 1, SECOND + 1, MS + 1L, MS + 1_999L, 20),
                lookup(MS + 1L, MS + 1_999L));
    }

    /** Capture the actual JDBC bindings without a server or stored positions. */
    private static List<Object> lookup(long from, long to) throws SQLException {
        Map<Integer, Object> bindings = new TreeMap<>();
        var rows = stub(ResultSet.class, (proxy, method, args) -> switch (method.getName()) {
            case "next" -> false;
            case "close" -> null;
            default -> throw new AssertionError(method);
        });
        var statement = stub(PreparedStatement.class, (proxy, method, args) -> switch (method.getName()) {
            case "setLong", "setInt", "setString" -> bindings.put((Integer) args[0], args[1]);
            case "executeQuery" -> rows;
            case "close" -> null;
            default -> throw new AssertionError(method);
        });
        var connection = stub(Connection.class, (proxy, method, args) -> {
            assertEquals("prepareStatement", method.getName());
            String sql = (String) args[0];
            assertTrue(sql.contains("time * 1000 ELSE time END AS sampled_ms"));
            assertTrue(sql.contains("WHERE uuid = ? AND (time BETWEEN ? AND ? OR time BETWEEN ? AND ?)"));
            assertTrue(sql.contains("ORDER BY sampled_ms DESC LIMIT ?"));
            return statement;
        });
        assertTrue(Queryer.queryRecentPositions(connection, "synthetic", from, to, 20).isEmpty());
        return List.copyOf(bindings.values());
    }

    private static <T> T stub(Class<T> type, InvocationHandler handler) {
        return type.cast(Proxy.newProxyInstance(type.getClassLoader(), new Class<?>[] {type}, handler));
    }
}
