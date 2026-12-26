# Profile artwork

The English and Turkish profiles use standalone SVGs. Use a width-only source for narrow screens. GitHub rewrites color-scheme conditions for explicit themes, including combined queries. The mobile SVG carries its own background and palette. The cover animates with CSS and respects reduced motion. All text is outlined in Geist so the artwork needs no external fonts, scripts, statistics service or scheduled workflows.

## Rebuild

Use Python 3 with FontTools. Run from the repository root. The [Geist license](../assets/OFL-Geist.txt) accompanies the artwork. The six technology marks come from [Simple Icons 11.15.0](https://github.com/simple-icons/simple-icons/tree/11.15.0) under CC0. All trademarks belong to their owners.

```sh
inputs=$(mktemp -d)
curl -fsSL 'https://raw.githubusercontent.com/google/fonts/main/ofl/geist/Geist%5Bwght%5D.ttf' -o "$inputs/Geist.ttf"
for name in rust csharp swift typescript react postgresql
do
  curl -fsSL "https://raw.githubusercontent.com/simple-icons/simple-icons/11.15.0/icons/$name.svg" -o "$inputs/$name.svg"
done
python3 design/generate-art.py --font "$inputs/Geist.ttf" --icons "$inputs"
```

The original Geist input has SHA-256 `73894e0448cae90a92b6c2f8732b7bb9acb7b94c418bff559dad4a18e1de9659`. Product marks are maintained separately using the studio’s brand assets. Check both languages, color schemes and screen sizes when changing the artwork.
