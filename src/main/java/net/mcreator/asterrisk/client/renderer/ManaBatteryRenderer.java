package net.mcreator.asterrisk.client.renderer;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.mcreator.asterrisk.AsterRiskMod;
import net.mcreator.asterrisk.block.entity.ManaBatteryBlockEntity;
import net.mcreator.asterrisk.block.entity.ManaBatteryBlockEntity.TransferMode;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;

/**
 * マナバッテリーの面別モードをオーバーレイ表示するレンダラー。
 *
 * 各面の中央に小さなマーカーを描画し、転送モードを色で示す:
 * - 入力のみ: 青
 * - 出力のみ: オレンジ
 * - 双方向:   紫
 */
public class ManaBatteryRenderer implements BlockEntityRenderer<ManaBatteryBlockEntity> {

    private static final ResourceLocation OVERLAY =
        ResourceLocation.fromNamespaceAndPath(AsterRiskMod.MODID, "textures/block/mana_battery_overlay.png");

    /** マーカーの半径（ブロック単位） */
    private static final float HALF_SIZE = 0.16F;
    /** Zファイティング回避用の浮かせ量 */
    private static final float EPSILON = 0.003F;

    // モードごとの色
    private static final int COLOR_IN = 0x3C8CFF;    // 青
    private static final int COLOR_OUT = 0xFF8C2A;   // オレンジ
    private static final int COLOR_BOTH = 0xB45CFF;  // 紫

    public ManaBatteryRenderer(BlockEntityRendererProvider.Context context) {
    }

    @Override
    public void render(ManaBatteryBlockEntity battery, float partialTick, PoseStack poseStack,
                       MultiBufferSource buffer, int packedLight, int packedOverlay) {

        VertexConsumer consumer = buffer.getBuffer(RenderType.entityCutoutNoCull(OVERLAY));

        for (Direction side : Direction.values()) {
            int color = colorOf(battery.getMode(side));
            renderFaceMarker(poseStack, consumer, side, color, packedLight, packedOverlay);
        }
    }

    private static int colorOf(TransferMode mode) {
        return switch (mode) {
            case INPUT_ONLY -> COLOR_IN;
            case OUTPUT_ONLY -> COLOR_OUT;
            case BIDIRECTIONAL -> COLOR_BOTH;
        };
    }

    /**
     * ブロックの各面にマーカーを1枚描画する。
     * ローカル+Z軸が対象の面を向くように回転させてから、XY平面に四角形を張る。
     */
    private void renderFaceMarker(PoseStack poseStack, VertexConsumer consumer, Direction side,
                                  int color, int packedLight, int packedOverlay) {
        poseStack.pushPose();

        // ブロック中心へ移動してから面の向きに回転
        poseStack.translate(0.5D, 0.5D, 0.5D);
        poseStack.mulPose(rotationFor(side));
        // 面の表面まで押し出す
        poseStack.translate(0.0D, 0.0D, surfaceOffset(side) + EPSILON);

        Matrix4f pose = poseStack.last().pose();
        Matrix3f normal = poseStack.last().normal();

        float r = ((color >> 16) & 0xFF) / 255.0F;
        float g = ((color >> 8) & 0xFF) / 255.0F;
        float b = (color & 0xFF) / 255.0F;

        // 反時計回りに4頂点（テクスチャは上下反転しないようVを合わせる）
        vertex(consumer, pose, normal, -HALF_SIZE, -HALF_SIZE, 0.0F, 1.0F, r, g, b, packedLight, packedOverlay);
        vertex(consumer, pose, normal, HALF_SIZE, -HALF_SIZE, 1.0F, 1.0F, r, g, b, packedLight, packedOverlay);
        vertex(consumer, pose, normal, HALF_SIZE, HALF_SIZE, 1.0F, 0.0F, r, g, b, packedLight, packedOverlay);
        vertex(consumer, pose, normal, -HALF_SIZE, HALF_SIZE, 0.0F, 0.0F, r, g, b, packedLight, packedOverlay);

        poseStack.popPose();
    }

    private static void vertex(VertexConsumer consumer, Matrix4f pose, Matrix3f normal,
                               float x, float y, float u, float v,
                               float r, float g, float b, int light, int overlay) {
        consumer.vertex(pose, x, y, 0.0F)
            .color(r, g, b, 1.0F)
            .uv(u, v)
            .overlayCoords(overlay)
            .uv2(light)
            .normal(normal, 0.0F, 0.0F, 1.0F)
            .endVertex();
    }

    /** ローカル+Zが指定方向を向くような回転 */
    private static Quaternionf rotationFor(Direction side) {
        return switch (side) {
            case SOUTH -> Axis.YP.rotationDegrees(0.0F);
            case EAST -> Axis.YP.rotationDegrees(90.0F);
            case NORTH -> Axis.YP.rotationDegrees(180.0F);
            case WEST -> Axis.YP.rotationDegrees(270.0F);
            case UP -> Axis.XP.rotationDegrees(-90.0F);
            case DOWN -> Axis.XP.rotationDegrees(90.0F);
        };
    }

    /**
     * ブロック中心から各面までの距離。
     * マナバッテリーの当たり判定は box(1, 0, 1, 15, 14, 15) で上下非対称なので面ごとに異なる。
     */
    private static float surfaceOffset(Direction side) {
        return switch (side) {
            case DOWN -> 0.5F;      // y = 0
            case UP -> 0.375F;      // y = 14/16
            default -> 0.4375F;     // x/z = 1/16 .. 15/16
        };
    }
}
