# Yakuza 6: The Song of Life: correcciones de género por versión

Cifras exactas, contadas con un programa sobre los datos de corrección que hay en este repositorio
(`trabajo/revision_steam_0511/`, `trabajo/revision_contexto_0611/`, `trabajo/revision_2911/`). Se rehacen con
`python -X utf8 herramientas/contar_genero.py`; no se escriben a mano.

- **Sexo equivocado corregido:** el texto trataba a un personaje con el sexo que no es («Quiero probarlo yo misma» dicho
  por Kiryu, «avergonzado» dicho por la Mama).
- **Pasadas a forma neutra:** el juego no dice si quien habla o escucha es hombre o mujer, o la misma frase la dicen
  hombres y mujeres, así que se cambió por una que vale para los dos («¿Seguro?» -> «¿De verdad?»).
- Cada corrección es un texto distinto. **Lugares** = cuántas veces sale ese texto en el juego (se arregla una vez y queda
  bien en todos).

| Versión | Sexo equivocado corregido | Pasadas a forma neutra | Total de género | Concordancia de cosas (aparte) | Resto de la revisión | Correcciones de la versión |
|---|---|---|---|---|---|---|
| v1.0.4 | 7 | 2 | **9** (26 lugares) | 0 | 3 | 12 |
| v1.0.5 | 7 | 4 | **11** (36 lugares) | 0 | 677 | 688 |
| v1.0.6 | 6 | 29 | **35** | 0 | 57 | 92 |
| **Total** | 20 | 35 | **55** | 0 | | 792 |

v1.0.1 a v1.0.3 no tuvieron una revisión de género aparte: los errores que se encontraron después venían de ahí.

## Qué se revisó en cada versión

| Versión | Cómo se revisó |
|---|---|
| v1.0.4 | Tras un comentario en Steam («a veces el género está mal»). Se miraron las 3.158 líneas que describen a una persona, con su escena, hablante por hablante (`hablantes_y6.json`: 356 números de hablante con nombre y sexo). `cruce_genero.py` cruza todas las escenas. |
| v1.0.5 | Revisión de toda la traducción escena por escena. Las IA gratuitas marcaron 398 posibles errores y cada uno se decidió a mano con la escena delante. El género fue una parte (11 de 688). |
| v1.0.6 | La misma revisión que el Yakuza 5 v1.0.11: cada subtítulo de escena guarda el número de quien habla, y **el archivo de voz de ese número dice el sexo** (`speech_*_f_*` = mujer). Con eso salieron 6 errores más y 29 frases pasaron a forma neutra (espectadores del chat en vivo, jugadores de mahjong, gente sin nombre). |

## Qué se pasó (y por qué)

- **La v1.0.4 revisó 3.158 líneas, y aun así la v1.0.5 encontró 7 errores más y la v1.0.6 otros 6.** El mismo personaje
  tiene un número de hablante distinto en cada escena, y hasta la v1.0.6 no se usó la voz para saber el sexo de los que no
  tienen nombre.
- **Frases que dicen varias personas** (por ejemplo «You sure?», 12 veces, a hombres y a una mujer): un solo texto no
  puede ir en masculino y femenino a la vez, así que va en forma neutra.

## A tener en cuenta

- **Si el juego no dice el sexo, la frase va neutra.** Quedan así a propósito, no son olvidos.
- **Las opciones de respuesta de Kiryu en el cabaré** (que suben el rango de Riona y Sora) iban en femenino; arregladas
  en la v1.0.5.
- Las correcciones se comprobaron con programas celda a celda contra la versión publicada anterior: solo cambian las
  filas previstas, y al volver a extraer la versión armada salen las mismas filas. **No se vieron una por una en el
  juego.** Si ves alguna mal, avisa en Issues con la frase y dónde sale.
