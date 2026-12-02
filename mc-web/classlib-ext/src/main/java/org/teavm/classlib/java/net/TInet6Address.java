package org.teavm.classlib.java.net;

public final class TInet6Address extends TInetAddress {
    TInet6Address(String host, byte[] bytes) {
        super(host, bytes);
    }

    public int getScopeId() {
        return 0;
    }
}
