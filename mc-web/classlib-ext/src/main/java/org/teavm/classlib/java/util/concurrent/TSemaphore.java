package org.teavm.classlib.java.util.concurrent;

import org.teavm.classlib.java.lang.TObject;

/**
 * Counting semaphore for TeaVM fibers. Threads are cooperative, so permits only change hands when a thread
 * yields; blocked acquirers poll with a short sleep, which hands control to whoever can release.
 */
public class TSemaphore extends TObject implements java.io.Serializable {
    private int permits;
    private final boolean fair;

    public TSemaphore(int permits) {
        this(permits, false);
    }

    public TSemaphore(int permits, boolean fair) {
        this.permits = permits;
        this.fair = fair;
    }

    private static void pause() throws InterruptedException {
        Thread.sleep(1);
    }

    public void acquire() throws InterruptedException {
        acquire(1);
    }

    public void acquire(int count) throws InterruptedException {
        if (count < 0) {
            throw new IllegalArgumentException();
        }
        while (permits < count) {
            pause();
        }
        permits -= count;
    }

    public void acquireUninterruptibly() {
        acquireUninterruptibly(1);
    }

    public void acquireUninterruptibly(int count) {
        while (permits < count) {
            try {
                pause();
            } catch (InterruptedException e) {
                // keep waiting; the interrupt is restored below
                Thread.currentThread().interrupt();
            }
        }
        permits -= count;
    }

    public boolean tryAcquire() {
        return tryAcquire(1);
    }

    public boolean tryAcquire(int count) {
        if (count < 0) {
            throw new IllegalArgumentException();
        }
        if (permits >= count) {
            permits -= count;
            return true;
        }
        return false;
    }

    public boolean tryAcquire(long timeout, TTimeUnit unit) throws InterruptedException {
        return tryAcquire(1, timeout, unit);
    }

    public boolean tryAcquire(int count, long timeout, TTimeUnit unit) throws InterruptedException {
        long deadline = System.currentTimeMillis() + unit.toMillis(timeout);
        while (true) {
            if (tryAcquire(count)) {
                return true;
            }
            if (System.currentTimeMillis() >= deadline) {
                return false;
            }
            pause();
        }
    }

    public void release() {
        release(1);
    }

    public void release(int count) {
        if (count < 0) {
            throw new IllegalArgumentException();
        }
        permits += count;
    }

    public int availablePermits() {
        return permits;
    }

    public int drainPermits() {
        int drained = permits;
        permits = 0;
        return drained;
    }

    public boolean isFair() {
        return fair;
    }

    @Override
    public String toString() {
        return super.toString() + "[Permits = " + permits + "]";
    }
}
