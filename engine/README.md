# Cloth in kiran

What tawami is for [kiran](https://github.com/MacCracken/kiran), until kiran has it itself: a small project of its own, which takes kiran's released bundles as a game does, and tawami from the folder above.

- [`src/`](src/): the modules, as they go into kiran. What they do and how a game takes them is in [the guide](../docs/guides/cloth-in-kiran.md).
- [`kiran/`](kiran/): what needs a change in kiran: two words for levels. [The request](../docs/development/kiran-cloth.md) has the rest.
- [`tests/`](tests/): the suites. The gate runs them on three targets.
- [`programs/`](programs/): what is run by hand.

```sh
cyrius deps --features sound             # the first time
cyrius test tests/scenes.tcyr
bash picture.sh flag                     # draws build/flag.png, with a graphics card and mabda beside tawami
bash clothes.sh                          # a person in a cape, with ayatsuri beside tawami
bash levels.sh                           # cloth in a level, with a copy of the kiran beside tawami
```
