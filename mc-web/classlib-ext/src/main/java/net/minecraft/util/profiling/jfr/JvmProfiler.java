package net.minecraft.util.profiling.jfr;

import java.net.SocketAddress;
import java.nio.file.Path;
import net.minecraft.core.Holder;
import net.minecraft.network.ConnectionProtocol;
import net.minecraft.network.protocol.PacketType;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.profiling.jfr.callback.ProfiledDuration;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.chunk.storage.RegionFileVersion;
import net.minecraft.world.level.chunk.storage.RegionStorageInfo;
import net.minecraft.world.level.levelgen.structure.Structure;

/**
 * The browser build has no Flight Recorder, so the profiler is always the no-op one. The game's own interface
 * probes the module layer for jdk.jfr during class initialisation, which the browser runtime cannot answer; this
 * replacement declares the same methods and picks the no-op implementation directly.
 */
public interface JvmProfiler {
    JvmProfiler INSTANCE = new Disabled();

    boolean start(Environment environment);

    Path stop();

    boolean isRunning();

    boolean isAvailable();

    void onServerTick(float averageTickTime);

    void onClientTick(int fps);

    void onPacketReceived(ConnectionProtocol protocol, PacketType<?> type, SocketAddress address, int bytes);

    void onPacketSent(ConnectionProtocol protocol, PacketType<?> type, SocketAddress address, int bytes);

    void onRegionFileRead(RegionStorageInfo info, ChunkPos pos, RegionFileVersion version, int bytes);

    void onRegionFileWrite(RegionStorageInfo info, ChunkPos pos, RegionFileVersion version, int bytes);

    ProfiledDuration onWorldLoadedStarted();

    ProfiledDuration onChunkGenerate(ChunkPos pos, ResourceKey<Level> dimension, String name);

    ProfiledDuration onStructureGenerate(ChunkPos pos, ResourceKey<Level> dimension, Holder<Structure> structure);

    final class Disabled implements JvmProfiler {
        private static final ProfiledDuration NOTHING = success -> { };

        @Override
        public boolean start(Environment environment) {
            return false;
        }

        @Override
        public Path stop() {
            throw new IllegalStateException("Attempted to stop Flight Recorder, but it's not supported on this JVM");
        }

        @Override
        public boolean isRunning() {
            return false;
        }

        @Override
        public boolean isAvailable() {
            return false;
        }

        @Override
        public void onServerTick(float averageTickTime) {
        }

        @Override
        public void onClientTick(int fps) {
        }

        @Override
        public void onPacketReceived(ConnectionProtocol protocol, PacketType<?> type, SocketAddress address, int bytes) {
        }

        @Override
        public void onPacketSent(ConnectionProtocol protocol, PacketType<?> type, SocketAddress address, int bytes) {
        }

        @Override
        public void onRegionFileRead(RegionStorageInfo info, ChunkPos pos, RegionFileVersion version, int bytes) {
        }

        @Override
        public void onRegionFileWrite(RegionStorageInfo info, ChunkPos pos, RegionFileVersion version, int bytes) {
        }

        @Override
        public ProfiledDuration onWorldLoadedStarted() {
            return NOTHING;
        }

        @Override
        public ProfiledDuration onChunkGenerate(ChunkPos pos, ResourceKey<Level> dimension, String name) {
            return NOTHING;
        }

        @Override
        public ProfiledDuration onStructureGenerate(ChunkPos pos, ResourceKey<Level> dimension,
                Holder<Structure> structure) {
            return NOTHING;
        }
    }
}
