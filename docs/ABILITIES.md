# Abilities & powerups

How the game's powerups work, and how to add your own through the API.

> **Asset notice:** the game art shown below is the property of the game's rights
> holders, included **for documentation only** and **not** under this repo's MIT
> licence. Don't ship it in a mod. See [`../NOTICE.md`](../NOTICE.md).

## 1. What an ability is

In *Soviet Jump Game* an "ability" is a **powerup** — a temporary transformation
of the player. The game models them with the `PlayerMachine.PlayerPowerup` enum:

```csharp
public enum PlayerPowerup
{
    Normal, Super, Electric, Baseball, Beehive, Bomb,
    Disguise, Duck, Hammer, MatrySmall, Matryoshka, Tank
}
```

Each powerup changes the player's **art, palette, hitbox and behaviour**:

| Powerup | Effect | Pickup art |
| --- | --- | --- |
| `Normal` | base form | — |
| `Super` | powered-up form (`_big` sheets) | — |
| `Electric` | electric cannon / aura | ![electric](images/electric_cannon_projectile.png) |
| `Baseball` | bat swing | ![baseball](images/baseball_powerup.png) |
| `Beehive` | throwable beehive | ![bee](images/bee_powerup.png) |
| `Bomb` | placeable bomb | ![bomb](images/bomber_hat_powerup.png) |
| `Disguise` | changes appearance | ![disguise](images/disguise_powerup.png) |
| `Duck` | duck form (flap) | ![duck](images/duck_powerup.png) |
| `Hammer` | hammer attack | ![hammer](images/hammer_powerup.png) |
| `MatrySmall` / `Matryoshka` | nesting-doll forms | ![matry](images/matryoshka_powerup.png) |
| `Tank` | tank form (drive & shoot) | ![tank](images/tank_powerup.png) |

The player has **two** powerup slots:

- `CurrentPowerup` — the active form (the `PlayerPowerup` above).
- `InventoryPowerup` — the item being **held** (or `-1` for none).

### The powerup art in the build

Powerups are real textures in the game's bundle. The pickups (shown above, upscaled)
are drawn on broken blocks when a powerup drops; the hat/charge/projectile art is
used while the ability is active:

![hammer](images/hammer_powerup.png)
![beehive](images/beehive_projectile.png)
![bat charge](images/bat_charge.png)

Some powerups also **transform the player**, with their own full sprite sheets:

| Form | Sheets |
| --- | --- |
| ![tank](images/tank_idle.png) | **Tank** — `tank_idle`, `tank_run`, `tank_jump`, `tank_duck`, `tank_swim`, `tank_turnrun`, `tank_shoot`, `tank_spawn`, `tank_gibs` (all 64 px tall) |
| ![bee](images/bee_idle_small.png) | **Beehive** — `bee_idle_small`, `bee_run_small`, `bee_jump_small`, `bee_stunned_small`, … |

These are 64-px-tall sheets (the "big" form scale), so a powerup form is built the
same way as a character — see [`CHARACTERS.md`](CHARACTERS.md).

The full set is extracted to
[`references/assets/game/abilities/`](../references/assets/game/abilities/) (29
textures: the pickups `baseball_powerup`, `bee_powerup`, `bomber_hat_powerup`,
`disguise_powerup`, `duck_powerup`, `hammer_powerup`, `matryoshka_powerup`,
`tank_powerup`; projectiles `electric_cannon_projectile`, `beehive_projectile`;
and the Tank / Bee forms).

## 2. How a powerup is applied

The single entry point is `PlayerMachine.SetPowerup(PlayerPowerup newPowerup)`.
It resets per-powerup state (bat, bee, gravity, hitboxes), writes
`state.PowerupID` (networked), then calls:

- `SetPaletteBasedOnPowerup()` — picks the palette row for this powerup.
- `SetupHatBasedOnPowerup()` — hat art.
- `SetUpArtBasedOnPowerup()` — the sprite set.
- `DetermineHitbox()` — collider size.

The powerup is **networked state** (`state.PowerupID`), so it is applied on the
server and replicated; `OnInventoryPowerupIDValueChanged` and the
`CurrentPowerupID` callback keep clients in sync. Because of that, an ability that
changes gameplay must be **server-authoritative** — set it on the host.

## 3. Registering a custom ability (API)

The API exposes `AbilityDef`, which transforms a `PlayerMachine` on activate and
restores it on deactivate:

```csharp
using Sjg.Api;
using UnityEngine;

public class SpeedBoostMod : SjgMod
{
    protected override void OnApiReady()
    {
        SjgApi.Content.RegisterAbility(new AbilityDef {
            Id          = "speedboost",
            DisplayName = "Speed Boost",
            OnActivate  = m => m.MovementMultiplier = 2f,   // example field
            OnDeactivate= m => m.MovementMultiplier = 1f,
        });
    }
}
```

`OnActivate`/`OnDeactivate` receive the `PlayerMachine`, so you can drive any of
its fields or call `SetPowerup` on it. For a purely visual ability you can instead
reuse an existing `PlayerPowerup` and only add art.

## 4. Adding a new powerup *type*

Adding a **new enum value** means touching the game's own code paths, because
`SetPowerup`, the palette switch and the art switch all enumerate
`PlayerPowerup`. The practical route is:

1. **Reuse an existing `PlayerPowerup`** for the state machine and hitbox, and
   override only the **art and palette** (an `AnimatorOverrideController` + a
   palette texture — see [`CHARACTERS.md`](CHARACTERS.md)).
2. If you truly need new behaviour, hook the relevant `PlayerMachine` methods with
   Harmony (the API's `SjgApiPatches` shows the pattern) and key off your own id
   rather than a new enum value.

## 5. Art per powerup

Powerups are drawn from the character's sheets:

- `Normal` → the `_small` sheets.
- `Super` → the `_big` sheets.
- `_hold` sheets → used while `InventoryPowerup != -1`.

So a custom ability that shows new art is really a **character art** task: supply
the sheets for the form you want and point the skin at them.

## 6. Checklist

- [ ] Ability registered with a unique `Id`.
- [ ] Activation is server-authoritative if it affects gameplay.
- [ ] `OnDeactivate` fully restores the previous state.
- [ ] Art/palette supplied for the form you use (`_small` vs `_big`).
- [ ] Tested in a real round (see [`EXAMPLES.md`](EXAMPLES.md) for a test harness).

## 7. Notes

- `PlayerMachine` is a ~400 KB state machine; `SetPowerup` is around line 4593 of
  the game's decompiled `PlayerMachine.cs`.
- `BreakableBlock.PowerupTypes` is the loot table that decides which powerup a
  broken block drops — a good hook point for making your ability obtainable.
