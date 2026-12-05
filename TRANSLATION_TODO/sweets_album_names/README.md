# The sweets album - the hundred sweet names

`menu/sa_si001.tex` .. `menu/sa_si100.tex` are the plates the SWEETS ALBUM
shows: a rounded pink band with the sweet's name in kana, and the framed card
under it where the game draws the sweet itself.  They are 256x80 pictures, not
a tile atlas and not a text bank - the name is art, so the English had to be
painted onto the band.

**Translated and patched into the build.**  Every plate keeps the retail art,
palette included: `tools/paint_sweet_names.py` only wipes the pink band (index
0, the transparent page colour) and writes the English name in Cherry Bomb One,
light-blue body with a white rim, the retail look.  The white card, the rounded
corners and the frame are untouched.

Plate `000` is the locked entry - retail shows six question marks there - and
it was left alone.

| ROM texture | English name | ROM texture | English name |
|---|---|---|---|
| `sa_si001` | Cinnamon Roll | `sa_si051` | Bavarois |
| `sa_si002` | Shortcake | `sa_si052` | Orange Bavarois |
| `sa_si003` | Chocolate Cake | `sa_si053` | Strawberry Bavarois |
| `sa_si004` | Matcha Cake | `sa_si054` | Coffee Jelly |
| `sa_si005` | Cheesecake | `sa_si055` | Orange Jelly |
| `sa_si006` | Mont Blanc | `sa_si056` | Apple Pie |
| `sa_si007` | Rare Cheesecake | `sa_si057` | Strawberry Pie |
| `sa_si008` | Tiramisu | `sa_si058` | Banana Pie |
| `sa_si009` | Mille-feuille | `sa_si059` | Cherry Pie |
| `sa_si010` | Sweet Potato | `sa_si060` | Pumpkin Pie |
| `sa_si011` | Cupcake | `sa_si061` | Chiffon Cake |
| `sa_si012` | Strawberry Cupcake | `sa_si062` | Strawberry Chiffon |
| `sa_si013` | Choco Cupcake | `sa_si063` | Choco Chiffon |
| `sa_si014` | Matcha Cupcake | `sa_si064` | Banana Chiffon |
| `sa_si015` | Banana Cupcake | `sa_si065` | Matcha Chiffon |
| `sa_si016` | Almond Cookie | `sa_si066` | Chocolate Parfait |
| `sa_si017` | Choco Cookie | `sa_si067` | Strawberry Parfait |
| `sa_si018` | Chocolate Chip Cookie | `sa_si068` | Fruit Parfait |
| `sa_si019` | Matcha Cookie | `sa_si069` | Matcha Parfait |
| `sa_si020` | Ginger Cookie | `sa_si070` | Pudding Parfait |
| `sa_si021` | Vanilla Ice Cream | `sa_si071` | Apple |
| `sa_si022` | Strawberry Ice Cream | `sa_si072` | Cherry |
| `sa_si023` | Chocolate Ice Cream | `sa_si073` | Pear |
| `sa_si024` | Matcha Ice Cream | `sa_si074` | Orange |
| `sa_si025` | Cookie Sandwich Ice Cream | `sa_si075` | Grapefruit |
| `sa_si026` | Anpan | `sa_si076` | Grapes |
| `sa_si027` | Cream Bun | `sa_si077` | Persimmon |
| `sa_si028` | Melon Bun | `sa_si078` | Strawberry |
| `sa_si029` | Choco Croissant | `sa_si079` | Banana |
| `sa_si030` | Coffee Roll | `sa_si080` | Lemon |
| `sa_si031` | Eclair | `sa_si081` | Peach |
| `sa_si032` | Strawberry Eclair | `sa_si082` | Papaya |
| `sa_si033` | White Eclair | `sa_si083` | Pineapple |
| `sa_si034` | Strawberry Tart | `sa_si084` | Melon |
| `sa_si035` | Banana Tart | `sa_si085` | Watermelon |
| `sa_si036` | Donut | `sa_si086` | Orange Juice |
| `sa_si037` | Chocolate Donut | `sa_si087` | Strawberry Juice |
| `sa_si038` | Strawberry Donut | `sa_si088` | Grape Juice |
| `sa_si039` | Coconut Donut | `sa_si089` | Cream Soda |
| `sa_si040` | Caramel Donut | `sa_si090` | Tropical Juice |
| `sa_si041` | Strawberry Crepe | `sa_si091` | Almond Tofu |
| `sa_si042` | Marron Crepe | `sa_si092` | Strawberry Shaved Ice |
| `sa_si043` | Blueberry Crepe | `sa_si093` | Melon Shaved Ice |
| `sa_si044` | Choco Banana Crepe | `sa_si094` | Sweet Potato Yokan |
| `sa_si045` | Mille Crepe | `sa_si095` | Chestnut Yokan |
| `sa_si046` | Cream Puff | `sa_si096` | Anmitsu |
| `sa_si047` | Choco Cream Puff | `sa_si097` | Oshiruko |
| `sa_si048` | Strawberry Cream Puff | `sa_si098` | Daifuku |
| `sa_si049` | Pudding | `sa_si099` | Strawberry Daifuku |
| `sa_si050` | Pudding a la Mode | `sa_si100` | Sanshoku Dango |

To change a name, edit the PNG here and re-run the build (each `sa_si*.png` is
the finished plate, exactly 256x80 like its texture) - or edit `NAMES` in
`tools/paint_sweet_names.py` and regenerate it.
