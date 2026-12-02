package org.teavm.classlib.java.net;

import org.teavm.classlib.java.lang.TObject;

/** Browsers have no name resolution; only literal addresses and loopback exist. */
public class TInetAddress extends TObject implements java.io.Serializable {
    private final String host;
    final byte[] bytes;

    protected TInetAddress(String host, byte[] bytes) {
        this.host = host;
        this.bytes = bytes;
    }

    public static TInetAddress getByAddress(byte[] addr) throws TUnknownHostException {
        return getByAddress(null, addr);
    }

    public static TInetAddress getByAddress(String host, byte[] addr) throws TUnknownHostException {
        if (addr == null) {
            throw new TUnknownHostException("addr is null");
        }
        if (addr.length == 4) {
            return new TInet4Address(host, addr.clone());
        }
        if (addr.length == 16) {
            return new TInet6Address(host, addr.clone());
        }
        throw new TUnknownHostException("addr is of illegal length");
    }

    private static byte[] parseV4(String s) {
        String[] parts = s.split("\\.");
        if (parts.length != 4) {
            return null;
        }
        byte[] out = new byte[4];
        for (int i = 0; i < 4; i++) {
            try {
                int v = Integer.parseInt(parts[i]);
                if (v < 0 || v > 255) {
                    return null;
                }
                out[i] = (byte) v;
            } catch (NumberFormatException e) {
                return null;
            }
        }
        return out;
    }

    public static TInetAddress getByName(String host) throws TUnknownHostException {
        if (host == null || host.isEmpty() || host.equals("localhost")) {
            return getLoopbackAddress();
        }
        byte[] v4 = parseV4(host);
        if (v4 != null) {
            return new TInet4Address(null, v4);
        }
        if (host.contains(":")) {
            byte[] out = new byte[16];
            if (host.equals("::1")) {
                out[15] = 1;
            } else if (!host.equals("::")) {
                throw new TUnknownHostException(host);
            }
            return new TInet6Address(null, out);
        }
        throw new TUnknownHostException(host);
    }

    public static TInetAddress[] getAllByName(String host) throws TUnknownHostException {
        return new TInetAddress[] {getByName(host)};
    }

    public static TInetAddress getLocalHost() {
        return getLoopbackAddress();
    }

    public static TInetAddress getLoopbackAddress() {
        return new TInet4Address("localhost", new byte[] {127, 0, 0, 1});
    }

    public byte[] getAddress() {
        return bytes.clone();
    }

    public String getHostName() {
        return host != null ? host : getHostAddress();
    }

    public String getCanonicalHostName() {
        return getHostName();
    }

    public String getHostAddress() {
        StringBuilder sb = new StringBuilder();
        if (bytes.length == 4) {
            for (int i = 0; i < 4; i++) {
                if (i > 0) {
                    sb.append('.');
                }
                sb.append(bytes[i] & 0xff);
            }
        } else {
            for (int i = 0; i < 16; i += 2) {
                if (i > 0) {
                    sb.append(':');
                }
                sb.append(Integer.toHexString(((bytes[i] & 0xff) << 8) | (bytes[i + 1] & 0xff)));
            }
        }
        return sb.toString();
    }

    public boolean isLoopbackAddress() {
        if (bytes.length == 4) {
            return (bytes[0] & 0xff) == 127;
        }
        for (int i = 0; i < 15; i++) {
            if (bytes[i] != 0) {
                return false;
            }
        }
        return bytes[15] == 1;
    }

    public boolean isAnyLocalAddress() {
        for (byte b : bytes) {
            if (b != 0) {
                return false;
            }
        }
        return true;
    }

    public boolean isMulticastAddress() {
        return bytes.length == 4 ? (bytes[0] & 0xf0) == 0xe0 : (bytes[0] & 0xff) == 0xff;
    }

    public boolean isLinkLocalAddress() {
        return bytes.length == 4 ? (bytes[0] & 0xff) == 169 && (bytes[1] & 0xff) == 254
                : (bytes[0] & 0xff) == 0xfe && (bytes[1] & 0xc0) == 0x80;
    }

    public boolean isSiteLocalAddress() {
        if (bytes.length == 4) {
            int a = bytes[0] & 0xff;
            int b = bytes[1] & 0xff;
            return a == 10 || (a == 172 && b >= 16 && b <= 31) || (a == 192 && b == 168);
        }
        return (bytes[0] & 0xff) == 0xfe && (bytes[1] & 0xc0) == 0xc0;
    }

    @Override
    public String toString() {
        return (host != null ? host : "") + "/" + getHostAddress();
    }

    @Override
    public boolean equals(Object o) {
        return o instanceof TInetAddress && java.util.Arrays.equals(((TInetAddress) o).bytes, bytes);
    }

    @Override
    public int hashCode() {
        return java.util.Arrays.hashCode(bytes);
    }
}
