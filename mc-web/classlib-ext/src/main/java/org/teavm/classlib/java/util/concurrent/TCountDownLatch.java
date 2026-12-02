package org.teavm.classlib.java.util.concurrent;

import org.teavm.classlib.java.lang.TObject;

/** Latch for cooperative fibers: waiters poll with a short sleep so the counting threads get to run. */
public class TCountDownLatch extends TObject {
    private long count;

    public TCountDownLatch(int count) {
        if (count < 0) {
            throw new IllegalArgumentException("count < 0");
        }
        this.count = count;
    }

    public void await() throws InterruptedException {
        while (count > 0) {
            Thread.sleep(1);
        }
    }

    public boolean await(long timeout, TTimeUnit unit) throws InterruptedException {
        long deadline = System.currentTimeMillis() + unit.toMillis(timeout);
        while (count > 0) {
            if (System.currentTimeMillis() >= deadline) {
                return false;
            }
            Thread.sleep(1);
        }
        return true;
    }

    public void countDown() {
        if (count > 0) {
            count--;
        }
    }

    public long getCount() {
        return count;
    }

    @Override
    public String toString() {
        return super.toString() + "[Count = " + count + "]";
    }
}
