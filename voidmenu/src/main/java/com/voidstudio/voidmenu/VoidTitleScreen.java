package com.voidstudio.voidmenu;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.ConnectScreen;
import net.minecraft.client.gui.screens.OptionsScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.client.multiplayer.resolver.ServerAddress;
import net.minecraft.network.chat.Component;

public class VoidTitleScreen extends Screen {

    public VoidTitleScreen() {
        super(Component.literal("VoidServer"));
    }

    @Override
    protected void init() {
        int cx = this.width / 2;
        int y = this.height / 2 - 20;

        this.addRenderableWidget(Button.builder(Component.literal("Rejoindre VoidServer"), button -> joinServer())
                .bounds(cx - 100, y, 200, 20).build());
        this.addRenderableWidget(Button.builder(Component.translatable("menu.options"),
                        button -> this.minecraft.setScreen(new OptionsScreen(this, this.minecraft.options)))
                .bounds(cx - 100, y + 30, 98, 20).build());
        this.addRenderableWidget(Button.builder(Component.translatable("menu.quit"), button -> this.minecraft.stop())
                .bounds(cx + 2, y + 30, 98, 20).build());
    }

    private void joinServer() {
        String address = VoidMenu.serverAddress();
        ConnectScreen.startConnecting(this, this.minecraft, ServerAddress.parseString(address),
                new ServerData("VoidServer", address, false), false);
    }

    @Override
    public boolean shouldCloseOnEsc() {
        return false;
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        this.renderBackground(graphics);
        graphics.drawCenteredString(this.font, this.title, this.width / 2, this.height / 2 - 50, 0xFFFFFF);
        super.render(graphics, mouseX, mouseY, partialTick);
    }
}
