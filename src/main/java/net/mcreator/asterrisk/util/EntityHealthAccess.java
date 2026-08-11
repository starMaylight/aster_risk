package net.mcreator.asterrisk.util;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.world.entity.LivingEntity;

import javax.annotation.Nullable;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;

/**
 * LivingEntityの体力をSynchedEntityDataへ直接書き込むためのアクセサ。
 */
public final class EntityHealthAccess {

    @Nullable
    private static EntityDataAccessor<Float> healthAccessor;
    /** 一度特定に失敗したら以降は試行しない */
    private static boolean unavailable = false;

    private EntityHealthAccess() {
    }

    /**
     * 体力をSynchedEntityDataへ直接書き込む。
     *
     * @return 書き込めたらtrue（アクセサを特定できない場合はfalse）
     */
    public static boolean setRawHealth(LivingEntity entity, float health) {
        EntityDataAccessor<Float> accessor = resolveAccessor(entity);
        if (accessor == null) {
            return false;
        }
        try {
            entity.getEntityData().set(accessor, health);
            return true;
        } catch (Throwable t) {
            unavailable = true;
            return false;
        }
    }

    @Nullable
    @SuppressWarnings("unchecked")
    private static EntityDataAccessor<Float> resolveAccessor(LivingEntity entity) {
        if (healthAccessor != null || unavailable) {
            return healthAccessor;
        }

        try {
            for (Field field : LivingEntity.class.getDeclaredFields()) {
                if (!Modifier.isStatic(field.getModifiers())) continue;
                if (!EntityDataAccessor.class.isAssignableFrom(field.getType())) continue;

                field.setAccessible(true);
                Object raw = field.get(null);
                if (!(raw instanceof EntityDataAccessor<?> candidate)) continue;

                // 実際に読み出して、現在の体力と一致するFloat値ならDATA_HEALTH_ID
                Object value = entity.getEntityData().get(candidate);
                if (value instanceof Float current && current == entity.getHealth()) {
                    healthAccessor = (EntityDataAccessor<Float>) candidate;
                    return healthAccessor;
                }
            }
        } catch (Throwable t) {
            // マッピング差異・SecurityManager等で失敗した場合は無効化
        }

        unavailable = true;
        return null;
    }
}
