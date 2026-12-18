package justfatlard.lever_torch.gametest;

import justfatlard.pandorical.api.PandoricalApi;
import justfatlard.pandorical.gametest.Pictures;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerConnection;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.Vec3;

/**
 * The picture for the readme and the mod page: an iron door in a brick wall between two torches,
 * one of them a lever torch pulled down, and the door standing open for it.
 */
public final class Showcase implements FabricClientGameTest {
	private static final long SEED = 20261218L;
	private static final int DUSK = 12800;
	private static final String TORCH = "lever-torch-justfatlard:lever_torch";

	@Override
	public void runTest(ClientGameTestContext context) {
		// Only a picture comes of this, so without -Ppictures its world is not built at all.
		if (!Pictures.wanted()) return;
		try (TestSingleplayerContext world = Pictures.world(context, SEED)) {
			TestServerContext server = world.getServer();
			TestServerConnection connection = world.getConnection();
			server.waitFor(s -> PandoricalApi.isContentReady(connection.getServerPlayer()));
			Pictures.stage(context, server, DUSK);

			BlockPos at = server.computeOnServer(s -> {
				BlockPos spawn = connection.getServerPlayer().blockPosition();
				BlockPos ground = Pictures.dryGround(s.overworld(), spawn.getX(), spawn.getZ(), 24);
				if (ground != null) Pictures.clearAround(s.overworld(), ground, 9, 8);
				return ground;
			});
			if (at == null) throw new AssertionError("no dry ground near spawn");
			int x = at.getX(), y = at.getY(), z = at.getZ();

			// Level ground in front, and a brick wall facing south with a doorway in it.
			fill(server, x - 5, y - 1, z - 1, x + 5, y - 1, z + 6, "minecraft:stone_bricks");
			fill(server, x - 5, y, z - 1, x + 5, y + 5, z + 6, "minecraft:air");
			fill(server, x - 5, y, z - 1, x + 5, y + 4, z - 1, "minecraft:bricks");
			// Left: a lever torch at rest, which is any torch. Right: one pulled, beside the door,
			// which it opens the way a lever there would.
			server.runCommand("setblock %d %d %d %s[face=wall,facing=south,powered=false]".formatted(x - 1, y + 1, z, TORCH));
			server.runCommand("setblock %d %d %d %s[face=wall,facing=south,powered=true]".formatted(x + 1, y + 1, z, TORCH));
			server.runCommand("setblock %d %d %d minecraft:wall_torch[facing=south]".formatted(x - 3, y + 2, z));
			server.runCommand("setblock %d %d %d minecraft:wall_torch[facing=south]".formatted(x + 3, y + 2, z));
			// Set open, as the torch's signal through the bricks holds it: a setblock tells only the
			// torch's own neighbours, and the door is not one of them.
			server.runCommand("setblock %d %d %d minecraft:iron_door[half=lower,facing=south,open=true,powered=true]".formatted(x, y, z - 1));
			server.runCommand("setblock %d %d %d minecraft:iron_door[half=upper,facing=south,open=true,powered=true]".formatted(x, y + 1, z - 1));
			context.waitTicks(10);

			Vec3 target = new Vec3(x + 0.5, y + 1.3, z - 0.5);
			Pictures.look(server, new Vec3(x + 1.6, y + 0.2, z + 4.6), target);
			Pictures.shoot(context, connection, "lever-torch-door");
		}
	}

	private static void fill(TestServerContext server, int x1, int y1, int z1, int x2, int y2, int z2, String block) {
		server.runCommand("fill %d %d %d %d %d %d %s".formatted(x1, y1, z1, x2, y2, z2, block));
	}
}
