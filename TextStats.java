import com.sun.net.httpserver.HttpServer;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;

/** Small Java service for Help Me AI: counts words and sentences in a source and estimates reading time.
 *  POST /stats with the plain text as the body, answer is JSON. Run: java TextStats.java */
public class TextStats {
    static String stats(String text) {
        String trimmed = text.trim();
        int words = trimmed.isEmpty() ? 0 : trimmed.split("\\s+").length;
        int sentences = trimmed.isEmpty() ? 0 : trimmed.split("[.!?؟\\n]+").length;
        int minutes = Math.max(1, Math.round(words / 150f));          // about 150 words per minute for study text
        return "{\"words\":" + words + ",\"sentences\":" + sentences + ",\"readMinutes\":" + minutes + "}";
    }

    public static void main(String[] args) throws Exception {
        int port = args.length > 0 ? Integer.parseInt(args[0]) : 8081;
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", port), 0);
        server.createContext("/stats", exchange -> {
            String body = new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
            byte[] out = stats(body).getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().add("Content-Type", "application/json; charset=utf-8");
            exchange.sendResponseHeaders(200, out.length);
            try (OutputStream os = exchange.getResponseBody()) { os.write(out); }
        });
        server.start();
        System.out.println("TextStats listening on " + port);
    }
}
