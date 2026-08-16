package net.mcreator.asterrisk.item.tool;

import net.mcreator.asterrisk.util.TooltipHelper;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.*;

import javax.annotation.Nullable;
import java.util.List;

/**
 * 隕鉄のツールセット
 * 高耐久だが重く、振りが遅い
 */
public class MeteoriteToolItems {

    private static void appendMeteoriteTooltip(List<Component> tooltip) {
        TooltipHelper.addStat(tooltip, ChatFormatting.GRAY, "tooltip.aster_risk.meteorite_tool.heavy");
        TooltipHelper.addStat(tooltip, ChatFormatting.GRAY, "tooltip.aster_risk.meteorite_tool.durable");
    }

    public static class MeteoritePickaxe extends PickaxeItem {
        public MeteoritePickaxe(Properties properties) {
            super(ModToolTiers.METEORITE, 1, -3.0f, properties);
        }

        @Override
        public void appendHoverText(ItemStack stack, @Nullable net.minecraft.world.level.Level level,
                                    List<Component> tooltip, TooltipFlag flag) {
            super.appendHoverText(stack, level, tooltip, flag);
            appendMeteoriteTooltip(tooltip);
        }
    }

    public static class MeteoriteAxe extends AxeItem {
        public MeteoriteAxe(Properties properties) {
            super(ModToolTiers.METEORITE, 6.5f, -3.3f, properties);
        }

        @Override
        public void appendHoverText(ItemStack stack, @Nullable net.minecraft.world.level.Level level,
                                    List<Component> tooltip, TooltipFlag flag) {
            super.appendHoverText(stack, level, tooltip, flag);
            appendMeteoriteTooltip(tooltip);
        }
    }

    public static class MeteoriteShovel extends ShovelItem {
        public MeteoriteShovel(Properties properties) {
            super(ModToolTiers.METEORITE, 1.5f, -3.2f, properties);
        }

        @Override
        public void appendHoverText(ItemStack stack, @Nullable net.minecraft.world.level.Level level,
                                    List<Component> tooltip, TooltipFlag flag) {
            super.appendHoverText(stack, level, tooltip, flag);
            appendMeteoriteTooltip(tooltip);
        }
    }

    public static class MeteoriteHoe extends HoeItem {
        public MeteoriteHoe(Properties properties) {
            super(ModToolTiers.METEORITE, -3, -0.5f, properties);
        }

        @Override
        public void appendHoverText(ItemStack stack, @Nullable net.minecraft.world.level.Level level,
                                    List<Component> tooltip, TooltipFlag flag) {
            super.appendHoverText(stack, level, tooltip, flag);
            appendMeteoriteTooltip(tooltip);
        }
    }
}
