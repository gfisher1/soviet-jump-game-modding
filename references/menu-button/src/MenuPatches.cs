using System;
using System.Linq;
using HarmonyLib;
using Sjg.Api;
using UnityEngine;

/// <summary>
/// Adds a "MY MOD" entry to the game's main menu.
///
/// The main menu entries are the OptionsMenu.TitleMain enum values, stored as
/// MenuItem objects in OptionsMenu.MenuItems and shown by scene-placed
/// OptionsButton components. To add one we:
///   1. make the TitleMain category one entry longer,
///   2. configure the extra MenuItem that PopulateMenuItems now creates, and
///   3. clone a *visible* button so the entry is shown.
/// </summary>
internal static class MenuPatches
{
    private static bool _cloned;

    // 1. Tell the menu its TitleMain category is one longer.
    [HarmonyPatch(typeof(OptionsMenu), "GetCategoryCountByCategory")]
    [HarmonyPostfix]
    static void Count_Postfix(OptionsMenu.Categories category, ref int __result)
    {
        if (category == OptionsMenu.Categories.TitleMain)
            __result += 1;
    }

    // 2. Configure the new MenuItem and clone a button to display it.
    [HarmonyPatch(typeof(OptionsMenu), "PopulateMenuItems")]
    [HarmonyPostfix]
    static void Populate_Postfix(OptionsMenu __instance)
    {
        try
        {
            if (!OptionsMenu.MenuItems.TryGetValue(OptionsMenu.Categories.TitleMain, out var list)
                || list.Count == 0)
                return;

            var item = list[list.Count - 1];        // the extra slot (index = old count)
            item.Style = OptionsMenu.MenuItem.ItemStyle.Button;
            item.SetTitleFromEnum = false;          // index 14 has no enum name
            item.TitleString = "MY MOD";
            item.CurrentButtonAction = () => SjgApi.Info("My Mod button pressed!");

            if (_cloned)
                return;
            _cloned = true;

            var buttons = Resources.FindObjectsOfTypeAll<OptionsButton>()
                .Where(b => b.Category == OptionsMenu.Categories.TitleMain
                            && b.gameObject.scene.IsValid())
                .ToList();

            // The visible menu is the vertical column at x == 0 (Matchmaking .. Exit).
            var column = buttons
                .Where(b => b.gameObject.activeInHierarchy
                            && Mathf.Abs(((RectTransform)b.transform).anchoredPosition.x) < 1f)
                .OrderBy(b => ((RectTransform)b.transform).anchoredPosition.y)
                .ToList();

            var template = column.LastOrDefault() ?? buttons.FirstOrDefault();
            if (template == null)
            {
                SjgApi.Warn("MenuButtonDemo: no visible TitleMain button found to clone.");
                return;
            }

            float pitch = column.Count > 1
                ? Mathf.Abs(((RectTransform)column[1].transform).anchoredPosition.y
                            - ((RectTransform)column[0].transform).anchoredPosition.y)
                : 16f;

            var go = UnityEngine.Object.Instantiate(template.gameObject, template.transform.parent);
            go.name = "MyModButton";
            go.SetActive(true);
            go.transform.SetAsLastSibling();

            var btn = go.GetComponent<OptionsButton>();
            btn.Category = OptionsMenu.Categories.TitleMain;
            btn.TitleMainIndex = (OptionsMenu.TitleMain)item.Index;
            btn.CurrentOptionIndex = item.Index;

            var rt = (RectTransform)btn.transform;
            rt.anchoredPosition = ((RectTransform)template.transform).anchoredPosition
                                  + new Vector2(0f, pitch);

            // Register now: the clone's own Start may run after the menu has built.
            OptionsMenu.Instance.RegisterButton(btn);
            btn.OnTitleTextChange(item.TitleString);

            SjgApi.Info($"MenuButtonDemo: added 'MY MOD' at index {item.Index}, "
                      + $"cloned from '{template.name}' at {rt.anchoredPosition} (pitch {pitch}).");
        }
        catch (Exception e)
        {
            SjgApi.Error($"MenuButtonDemo: Populate_Postfix failed: {e}");
        }
    }

    // 3. The scene buttons carry a placeholder label until RegisterButton sets it
    //    from the MenuItem. Force our clone's label and log the match.
    [HarmonyPatch(typeof(OptionsMenu), "RegisterButton")]
    [HarmonyPostfix]
    static void Register_Postfix(OptionsButton button)
    {
        if (button.Category != OptionsMenu.Categories.TitleMain)
            return;

        OptionsMenu.MenuItems.TryGetValue(OptionsMenu.Categories.TitleMain, out var list);
        var mi = list?.FirstOrDefault(x => x.Index == button.CurrentOptionIndex);

        if (button.name == "MyModButton")
        {
            SjgApi.Info($"MenuButtonDemo: RegisterButton '{button.name}' idx={button.CurrentOptionIndex} "
                      + $"matched={(mi != null)} title='{(mi != null ? mi.TitleString : "<none>")}'");
            if (mi != null)
                button.OnTitleTextChange(mi.TitleString);
        }
    }
}
