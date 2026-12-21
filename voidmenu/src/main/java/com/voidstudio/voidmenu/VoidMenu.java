package com.voidstudio.voidmenu;

import net.minecraftforge.fml.common.Mod;

/** Client-side mod: replaces the main menu with a single "Join" button, Options and Quit. */
@Mod(VoidMenu.MODID)
public class VoidMenu {
    public static final String MODID = "voidmenu";

    /** Server address, set by the launcher with -Dvoidmenu.server=host:port. */
    public static final String DEFAULT_SERVER = "mcgraw-accelerate.tun.ply.gg";

    public VoidMenu() {
    }

    public static String serverAddress() {
        return System.getProperty("voidmenu.server", DEFAULT_SERVER);
    }
}
