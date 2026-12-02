package org.teavm.classlib.java.lang.management;

import java.util.List;

public interface TRuntimeMXBean {
    List<String> getInputArguments();

    long getUptime();

    long getStartTime();

    String getName();

    String getVmName();

    String getVmVendor();

    String getVmVersion();

    String getSpecVersion();
}
