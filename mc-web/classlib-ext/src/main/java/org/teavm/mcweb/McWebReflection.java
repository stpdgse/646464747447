package org.teavm.mcweb;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Set;
import org.teavm.classlib.ReflectionContext;
import org.teavm.classlib.ReflectionSupplier;
import org.teavm.model.MethodDescriptor;
import org.teavm.model.MethodReader;

/**
 * Classes that library code instantiates through {@code Class.getConstructor()}. TeaVM only keeps constructors
 * that are declared reachable by reflection, so they are listed here (see META-INF/services).
 */
public final class McWebReflection implements ReflectionSupplier {
    /** Classes whose public constructors must stay available at run time. */
    private static final Set<String> CONSTRUCTIBLE = Set.of(
            // Netty's ReflectiveChannelFactory builds the in-memory channels the integrated server talks over
            "io.netty.channel.local.LocalServerChannel",
            "io.netty.channel.local.LocalChannel");

    @Override
    public Collection<MethodDescriptor> getAccessibleMethods(ReflectionContext context, String className) {
        if (!CONSTRUCTIBLE.contains(className)) {
            return List.of();
        }
        var cls = context.getClassSource().get(className);
        if (cls == null) {
            return List.of();
        }
        List<MethodDescriptor> constructors = new ArrayList<>();
        for (MethodReader method : cls.getMethods()) {
            if (method.getName().equals("<init>")) {
                constructors.add(method.getDescriptor());
            }
        }
        return constructors;
    }
}
