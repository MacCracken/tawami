# Wind

What the air does to cloth and rope, with numbers from [pavan](https://github.com/MacCracken/pavan). The [flag](../examples/flag.cyr) is a whole program.

## Air

```cyrius
var air: TawamiAir;
tawami_still_air(&air);                                  # 1.225 kg/m³, no wind
air.x = 5.0;                                             # m/s, the way it blows
tawami_air(&w, &air);
```

From then on the air presses on every face, and on every rope that has a thickness (`tawami_thick`). It also slows what falls, so a cloth that is dropped falls as cloth does.

| Number | What | From where |
|---|---|---|
| `density` | kg/m³ | `pavan_standard_density(height above the sea)` |
| `plate` | the pressure where the wind meets the cloth squarely | 1.2; 2.0 for a long strip ([ADR 0021](../adr/0021-the-air-meets-plates.md)) |
| `round` | the same for a rope | 1.1 |
| `skin` | how it rubs along the cloth | `pavan_skin_friction_turbulent(re)`, about 0.004 for a flag; 0 leaves it out |

## Gusts

`tawami_wind(&w, x, y, z)` changes the wind and nothing else. Call it before each frame, with what the weather in your program says.

## Stronger higher up

pavan has the wind over grass, a town or the sea. Its x and y lie over the ground and its z goes up; tawami has y up, so pavan's (x, y, z) is (x, z, -y) here.

```cyrius
var way: PavanWindField;
pavan_wind_from_speed_direction(&way, 1.0, direction);              # which way, of length 1
var high: f64 = 0.03;                                               # the roughness of grass, in metres
for (var i = 0; i < 70; i = i + 1) {
    var there: f64 = pavan_log_wind_profile(8.0, high, 10.0, 0.03); # 8 m/s in 10 m
    tawami_wind_at(&w, high, there * way.x, there * way.z, -there * way.y);
    high = high * 1.1;
}
```

`tawami_wind_at` takes heights from below to above, up to 256. Between two of them the wind changes evenly. With heights that grow by a tenth, that is 0.0016 m/s off from the logarithm at most, in a wind of 8 m/s. `tawami_wind` and `tawami_air` begin anew.

## In a model

A cloth in a steady wind has a resting place, and `tawami_rest` finds it, as without wind. In a strong one it flaps, and has none ([note 014](../architecture/014-what-flaps-has-no-rest.md)). For the picture of a flag that flies, stop after some seconds of `tawami_frame`.

A flag that flaps runs into itself. `tawami_each_other` keeps it from passing through.

## In your project

`cyrius.cyml` lists both, and neither needs the other:

```toml
[deps.pavan]
git = "https://github.com/MacCracken/pavan.git"
tag = "2.1.1"
modules = ["dist/pavan.cyr"]
```
