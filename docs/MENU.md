# Adding to the menu

How *Soviet Jump Game*'s menu works, and how to add your own entry to it.

The main menu is the Unity scene **`menu`**. It is built with uGUI and driven by
two scripts:

- **`TitleMenu`** — the screen controller. It runs a `MenuState` machine (splash →
  auth → `MainMenu` → options/customize/shop) and owns `CurrentMenu` (an
  `OptionsMenu`).
- **`OptionsMenu`** — the **list/navigation** state machine. It owns the list of
  menu entries and which one is selected.

## 1. The data model

`OptionsMenu` defines three things you need to know:

```csharp
public enum Menus { Title, Options, Customize, Shop, CapitalistCorner, PrivateMatchHosting }

public enum Categories { TitleMain, TitleMatchmaking, TitleUpdates, TitleCredits,
    Controls, Display, Audio, Network, Character, Sound, Effect, Shop, JumpCoin,
    Voucher, CustomizeGlobal, TitleResults, CapitalistCornerMain,
    PrivateMatchHostingMain, ShopNavigation, SuperCharge }

public enum TitleMain { Matchmaking, Customize, Shop, Options, Exit, Stats,
    Credits, Updates, Vouchers, Practice, ObjectiveA, ObjectiveB, ObjectiveC, ObjectiveD }
```

The **main menu entries are the `TitleMain` enum values** — one per button.

The entries themselves are `MenuItem` objects, stored per category:

```csharp
public static Dictionary<Categories, List<MenuItem>> MenuItems;
```

`MenuItem` holds the button's `Index`, `Style`, `TitleString` and, most
importantly, the callbacks:

```csharp
public ButtonAction CurrentButtonAction;   // what pressing it does
public Selected OnSelected;                // what selecting it does
```

`MenuItems` is rebuilt by `OptionsMenu.PopulateMenuItems()` in `Awake()`. The
number of entries per category comes from the enum length:

```csharp
private int TitleMainCount = Enum.GetNames(typeof(TitleMain)).Length;   // 14
```

## 2. How a button binds

The buttons are **placed in the scene** — they are not created from code. Each
`OptionsButton` has a serialized `Category` and an index field (e.g.
`TitleMainIndex`). In `Start()` it turns that into `CurrentOptionIndex` and
registers with the menu:

```csharp
// OptionsButton.Start()
CurrentOptionIndex = (int)TitleMainIndex;
OptionsMenu.Instance.RegisterButton(this);
```

`RegisterButton` finds the matching `MenuItem` (same `Category` + `Index`) and
wires the button's `OnButton` into `CurrentButtonAction`, then sets the label from
`MenuItem.TitleString`.

So an entry needs **two** things: a `MenuItem` in `MenuItems`, and an
`OptionsButton` in the scene to display it.

## 3. Strategy A — repurpose an existing button (simplest)

Several `TitleMain` entries are conditional or rarely used (`Stats`, `Credits`,
`Updates`, `Vouchers`, `Practice`, `ObjectiveA..D`). The least invasive way to add
functionality is to **take over one of them**:

```csharp
[HarmonyPatch(typeof(OptionsMenu), "PopulateMenuItems")]
[HarmonyPostfix]
static void Populate_Postfix()
{
    var item = OptionsMenu.MenuItems[OptionsMenu.Categories.TitleMain]
                           .FirstOrDefault(x => x.Index == (int)OptionsMenu.TitleMain.Credits);
    if (item == null) return;

    item.TitleString = "MY MOD";
    item.CurrentButtonAction = () => SjgApi.Info("My panel!");
}
```

The button already exists, so it relabels itself and now opens your panel. This is
the safest option because it touches no counts or navigation.

## 4. Strategy B — add a real new button

To add a genuinely new entry you extend the category by one and clone a button.
Three small Harmony patches do it. This is the code in
[`references/menu-button/`](../references/menu-button/), which was **verified in-game**
(see the screenshot below).

![The MY MOD button added to the main menu](../references/menu-button/screenshot.png)

### Step 1 — make `TitleMain` one longer

```csharp
[HarmonyPatch(typeof(OptionsMenu), "GetCategoryCountByCategory")]
[HarmonyPostfix]
static void Count_Postfix(OptionsMenu.Categories category, ref int __result)
{
    if (category == OptionsMenu.Categories.TitleMain)
        __result += 1;                 // 14 -> 15
}
```

`PopulateMenuItems` now builds one extra `MenuItem` (index `14`, with no `switch`
case, so it is blank until we configure it).

### Step 2 — configure the extra item and clone a button

```csharp
[HarmonyPatch(typeof(OptionsMenu), "PopulateMenuItems")]
[HarmonyPostfix]
static void Populate_Postfix(OptionsMenu __instance)
{
    var list = OptionsMenu.MenuItems[OptionsMenu.Categories.TitleMain];
    var item = list[list.Count - 1];            // the new slot (index 14)
    item.Style = OptionsMenu.MenuItem.ItemStyle.Button;
    item.SetTitleFromEnum = false;              // index 14 has no enum name!
    item.TitleString = "MY MOD";
    item.CurrentButtonAction = () => SjgApi.Info("My button pressed!");

    // The visible menu is the vertical column at x == 0 (Matchmaking .. Exit).
    // Other TitleMain buttons (Credits, Objectives, ...) sit off to the side.
    var buttons = Resources.FindObjectsOfTypeAll<OptionsButton>()
        .Where(b => b.Category == OptionsMenu.Categories.TitleMain
                    && b.gameObject.scene.IsValid())
        .ToList();
    var column = buttons
        .Where(b => b.gameObject.activeInHierarchy
                    && Mathf.Abs(((RectTransform)b.transform).anchoredPosition.x) < 1f)
        .OrderBy(b => ((RectTransform)b.transform).anchoredPosition.y)
        .ToList();

    var template = column.LastOrDefault() ?? buttons.FirstOrDefault();
    if (template == null) return;

    // Row pitch = spacing between two adjacent column buttons (16 units here).
    float pitch = column.Count > 1
        ? Mathf.Abs(((RectTransform)column[1].transform).anchoredPosition.y
                    - ((RectTransform)column[0].transform).anchoredPosition.y)
        : 16f;

    var go = UnityEngine.Object.Instantiate(template.gameObject, template.transform.parent);
    go.name = "MyModButton";
    go.SetActive(true);
    go.transform.SetAsLastSibling();

    var btn = go.GetComponent<OptionsButton>();
    btn.Category       = OptionsMenu.Categories.TitleMain;
    btn.TitleMainIndex = (OptionsMenu.TitleMain)item.Index;   // 14
    btn.CurrentOptionIndex = item.Index;

    // Place it one row above the top button, in the gap under the banner.
    ((RectTransform)btn.transform).anchoredPosition =
        ((RectTransform)template.transform).anchoredPosition + new Vector2(0f, pitch);

    // Register now: the clone's own Start may run after the menu has built.
    OptionsMenu.Instance.RegisterButton(btn);
    btn.OnTitleTextChange(item.TitleString);
}
```

### Why each part is needed

| Bit | Why |
| --- | --- |
| `SetTitleFromEnum = false` | `RegisterButton` otherwise calls `Enum.GetName(TitleMain, 14)`, which is **null**, and `Regex.Replace` throws. |
| pick the `x == 0` column | `Resources.FindObjectsOfTypeAll` also returns off-screen buttons (Credits, Objectives); cloning one puts your button off-screen. |
| `pitch`, not `sizeDelta.y` | The button `RectTransform` is a 1-unit container; the row spacing is 16 units. |
| manual `RegisterButton` | The clone's `Start` may run after the menu is built; register it yourself so it is never left inert. |

### Step 3 — the plugin

```csharp
[BepInPlugin("you.example.mymenubutton", "My Menu Button", "1.0.0")]
[BepInDependency(SjgApi.PluginGuid)]
public class MyMenuButtonMod : SjgMod
{
    protected override void OnLoad()
    {
        new Harmony("you.example.mymenubutton").PatchAll(typeof(MenuPatches));
    }
}
```

## 5. Opening your own panel

`CurrentButtonAction` can do anything. To show a screen, either:

- **Reuse an existing screen** — set `OptionsMenu.CurrentCategory` /
  `CurrentMenuIndex` (e.g. jump to `Categories.TitleCredits`), or
- **Build your own uGUI panel** — instantiate a prefab under the menu canvas and
  toggle it. `SjgApi.Events.Subscribe<MenuLoadedEvent>(...)` tells you the menu is
  up; `SjgApi.Game.MenuActive` reads/writes the options menu.

```csharp
item.CurrentButtonAction = () =>
{
    OptionsMenu.CurrentCategory = OptionsMenu.Categories.TitleCredits;
    OptionsMenu.CurrentMenuIndex = 0;
};
```

## 6. Testing & notes

- The menu scene is loaded before the game reaches `MainMenu`; patch in `OnLoad`
  so your Harmony patches are in place before `OptionsMenu.Awake` runs.
- Button **layout** is authored per resolution — after cloning, nudge
  `anchoredPosition` to fit. Check at 16:9 and 4:3.
- The auth mod's `AuthPatches` shows the guard pattern: offline, some menu code
  throws (`SteamApps.CurrentBetaName`), so a finalizer on `OptionsButton.LateUpdate`
  keeps the panel alive.
- Navigation bounds come from the same counts you patched, so the new entry is
  reachable with the D-pad/keys automatically.
- This is a reference implementation — verify in-game; the exact template button
  and offsets may need adjusting for your build.
