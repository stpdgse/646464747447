package org.teavm.classlib.java.util.concurrent;

import java.util.LinkedHashSet;
import org.teavm.classlib.java.util.TAbstractSet;
import org.teavm.classlib.java.util.TCollection;
import org.teavm.classlib.java.util.TIterator;

/** Iteration works on a snapshot, like the JDK class; scheduling is cooperative so no locking is needed. */
public class TCopyOnWriteArraySet<E> extends TAbstractSet<E> {
    private LinkedHashSet<E> items = new LinkedHashSet<>();

    public TCopyOnWriteArraySet() {
    }

    @SuppressWarnings("unchecked")
    public TCopyOnWriteArraySet(TCollection<? extends E> c) {
        for (Object o : (java.util.Collection<?>) (Object) c) {
            items.add((E) o);
        }
    }

    @Override
    public int size() {
        return items.size();
    }

    @Override
    public boolean contains(Object o) {
        return items.contains(o);
    }

    @Override
    public boolean add(E e) {
        if (items.contains(e)) {
            return false;
        }
        LinkedHashSet<E> copy = new LinkedHashSet<>(items);
        copy.add(e);
        items = copy;
        return true;
    }

    @Override
    public boolean remove(Object o) {
        if (!items.contains(o)) {
            return false;
        }
        LinkedHashSet<E> copy = new LinkedHashSet<>(items);
        copy.remove(o);
        items = copy;
        return true;
    }

    @Override
    public void clear() {
        items = new LinkedHashSet<>();
    }

    @Override
    public TIterator<E> iterator() {
        final java.util.Iterator<E> it = items.iterator();
        return new TIterator<E>() {
            @Override
            public boolean hasNext() {
                return it.hasNext();
            }

            @Override
            public E next() {
                return it.next();
            }

            @Override
            public void remove() {
                throw new UnsupportedOperationException();
            }
        };
    }
}
