package justfatlard.lever_torch.gametest;

import justfatlard.lever_torch.Main;
import justfatlard.pandorical.gametest.CreativePlacing;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;

/**
 * The lever torch sits in Redstone Blocks straight after the lever, and in Functional Blocks
 * straight after the redstone torch, the last of vanilla's torches.
 */
public final class CreativeTabPlacing implements FabricClientGameTest {
	private static final String MOD_ID = "lever-torch-justfatlard";

	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, MOD_ID, session -> CreativePlacing.check(session, MOD_ID)
			.after(CreativeModeTabs.REDSTONE_BLOCKS, Items.LEVER, Main.LEVER_TORCH_ITEM)
			.after(CreativeModeTabs.FUNCTIONAL_BLOCKS, Items.REDSTONE_TORCH, Main.LEVER_TORCH_ITEM)
			.verify());
		System.out.println("[lever-torch test] PASSED CreativeTabPlacing");
	}
}
