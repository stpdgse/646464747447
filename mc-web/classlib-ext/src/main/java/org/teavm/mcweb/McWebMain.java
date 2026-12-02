package org.teavm.mcweb;

/**
 * Browser entry point. Starts the game the way the official launcher would, with fixed offline
 * arguments. The page can later replace these through a JavaScript-provided argument list.
 */
public final class McWebMain {
    private McWebMain() {
    }

    public static void main(String[] args) throws Exception {
        // Netty probes Unsafe, MethodHandles and reflection at class-init time; none of that exists here
        System.setProperty("io.netty.noUnsafe", "true");
        System.setProperty("io.netty.tryReflectionSetAccessible", "false");
        System.setProperty("io.netty.noKeySetOptimization", "true");
        System.setProperty("io.netty.noPreferDirect", "true");
        System.setProperty("io.netty.leakDetection.level", "disabled");
        System.setProperty("io.netty.allocator.type", "unpooled");
        System.setProperty("io.netty.maxDirectMemory", "0");

        net.minecraft.util.ClassTreeIdRegistry reg = new net.minecraft.util.ClassTreeIdRegistry();
        Class<?> k = net.minecraft.world.entity.Mob.class;
        StringBuilder chain = new StringBuilder();
        for (Class<?> c = k; c != null; c = c.getSuperclass()) {
            chain.append(c.getName()).append(" <- ");
        }
        org.teavm.mcweb.host.WebHost.consoleLog("[idtest] chain " + chain + " ids "
                + reg.define(net.minecraft.world.entity.Entity.class) + ","
                + reg.define(net.minecraft.world.entity.LivingEntity.class) + ","
                + reg.define(k) + "," + reg.define(net.minecraft.world.entity.PathfinderMob.class));

        byte[] archive = org.teavm.mcweb.host.WebHost.archive();
        if (archive != null) {
            McWebResources.install(archive);
            System.out.println("[mcweb] resource archive installed: " + archive.length + " bytes");
        } else {
            System.out.println("[mcweb] no resource archive supplied by the page");
        }
        McWebResources.ensureDirectory(java.nio.file.Paths.get("/game"));
        java.nio.file.Path options = java.nio.file.Paths.get("/game/options.txt");
        if (!java.nio.file.Files.exists(options)) {
            // conservative first-run defaults for a single-threaded browser build; the settings screen changes them
            java.nio.file.Files.write(options, "renderDistance:4\nsimulationDistance:5\nmaxFps:60\nonboardAccessibility:false\n"
                    .getBytes(java.nio.charset.StandardCharsets.UTF_8));
        }
        String[] launch = {
            "--version", "26.3",
            "--username", "Player",
            "--uuid", "00000000-0000-0000-0000-000000000000",
            "--accessToken", "0",
            "--userType", "legacy",
            "--gameDir", "/game",
            "--assetsDir", "/launcher-assets",
            "--assetIndex", "34",
            "--width", "854",
            "--height", "480",
            "--offlineDeveloperMode",
            "--graphicsBackend", "opengl",
        };
        net.minecraft.client.main.Main.main(launch);
    }
}
