using BepInEx;
using HarmonyLib;
using Sjg.Api;

/// <summary>
/// Example mod: adds a "MY MOD" button to the main menu.
/// See docs/WALKTHROUGH.md (Part 2) and docs/MENU.md.
/// </summary>
[BepInPlugin(Guid, Name, Version)]
[BepInDependency(SjgApi.PluginGuid)]
public class MenuButtonMod : SjgMod
{
    public const string Guid = "games.gfi.sjg.menubuttondemo";
    public const string Name = "SJG Menu Button Demo";
    public const string Version = "1.0.0";

    protected override void OnLoad()
    {
        new Harmony(Guid).PatchAll(typeof(MenuPatches));
        SjgApi.Info($"{Name} {Version} loaded.");
    }
}
