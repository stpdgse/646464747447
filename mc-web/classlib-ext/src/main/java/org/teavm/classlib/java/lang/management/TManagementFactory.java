package org.teavm.classlib.java.lang.management;

import java.util.Collections;
import java.util.List;
import org.teavm.classlib.java.lang.TObject;

public final class TManagementFactory extends TObject {
    private TManagementFactory() {
    }

    public static TRuntimeMXBean getRuntimeMXBean() {
        final long started = System.currentTimeMillis();
        return new TRuntimeMXBean() {
            @Override
            public List<String> getInputArguments() {
                return Collections.<String>emptyList();
            }

            @Override
            public long getUptime() {
                return System.currentTimeMillis() - started;
            }

            @Override
            public long getStartTime() {
                return started;
            }

            @Override
            public String getName() {
                return "1@browser";
            }

            @Override
            public String getVmName() {
                return "TeaVM WebAssembly";
            }

            @Override
            public String getVmVendor() {
                return "TeaVM";
            }

            @Override
            public String getVmVersion() {
                return "0.16.0";
            }

            @Override
            public String getSpecVersion() {
                return "21";
            }
        };
    }

    public static TMemoryMXBean getMemoryMXBean() {
        long max = 2L * 1024 * 1024 * 1024;
        return new TMemoryMXBean() {
            @Override
            public TMemoryUsage getHeapMemoryUsage() {
                long total = Runtime.getRuntime().totalMemory();
                long free = Runtime.getRuntime().freeMemory();
                return new TMemoryUsage(0, Math.max(0, total - free), total, max);
            }

            @Override
            public TMemoryUsage getNonHeapMemoryUsage() {
                return new TMemoryUsage(0, 0, 0, -1);
            }
        };
    }

    public static TThreadMXBean getThreadMXBean() {
        return new TThreadMXBean() {
            @Override
            public boolean isObjectMonitorUsageSupported() {
                return false;
            }

            @Override
            public boolean isSynchronizerUsageSupported() {
                return false;
            }

            @Override
            public TThreadInfo[] dumpAllThreads(boolean m, boolean s) {
                return new TThreadInfo[] {new TThreadInfo(Thread.currentThread().getName())};
            }
        };
    }

    public static List<TGarbageCollectorMXBean> getGarbageCollectorMXBeans() {
        return Collections.emptyList();
    }
}
