---
name: bepinex-harmony
description: BepInEx 5 and HarmonyX basics for Unity Mono games — plugin structure, config, logging, and patching methods. Use when writing a BepInEx plugin or a Harmony patch.
---

# BepInEx 5 + HarmonyX

## Plugin

```csharp
[BepInPlugin("you.example.mod", "Mod", "1.0.0")]
public class MyPlugin : BaseUnityPlugin
{
    private void Awake()
    {
        Logger.LogInfo("loaded");
        var harmony = new Harmony("you.example.mod");
        harmony.PatchAll(typeof(MyPatches));
    }
}
```

- Drop the DLL in `BepInEx/plugins/`.
- `BepInDependency("other.guid")` (or `[BepInDependency]` on the class) orders loading.
- Config: `Config.Bind("Section", "Key", default, "description")`.
- Log: `Logger.LogInfo/Warning/Error`; output in `BepInEx/LogOutput.log`.

## Harmony patches

```csharp
[HarmonyPatch(typeof(SomeType), "SomeMethod")]
static class SomePatch
{
    [HarmonyPrefix]  static bool Prefix(/* args */) { return true; }  // false = skip original
    [HarmonyPostfix] static void Postfix(ref int __result) { }
    [HarmonyFinalizer] static Exception Finalizer(Exception __exception) => null; // swallow
}
```

- `__instance`, `__result`, `__state`, and the original args are available by name.
- `ref`/`out` args let you change them.
- Patch by reflection for overloads whose signatures vary between builds:
  `harmony.Patch(methodInfo, new HarmonyMethod(prefix))`.

## Patching Unity Mono games

- Decompile the target method first (ilspycmd) so you patch the right signature.
- Prefer a **prefix** that short-circuits a broken path over editing the original.
- Guard against running before the game is ready (singletons are null early).
- Don't patch the same method from two mods — route through a shared API instead.

## Common pitfalls

- `MonoBehaviour` singletons (`SingletonMonoBehaviour<T>.Instance`) are null until
  their scene loads.
- Coroutines must run on a live `MonoBehaviour` (a plugin object survives scene loads
  only if you `DontDestroyOnLoad` a helper).
- Exceptions in a prefix can abort the original method — wrap your code in try/catch.
