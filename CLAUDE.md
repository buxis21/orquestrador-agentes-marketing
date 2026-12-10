# Orquestador de agentes de marketing (Westlabs)

Contexto para Claude Code. Este repo continúa una conversación con Alba (Westlabs); el resumen completo está en `docs/conversacion.md`. Léelo antes de cambiar nada.

## Qué es

- Una página (artefacto de Claude) que Alba tiene instalada como app de escritorio. Artefacto: https://claude.ai/artifact/HTHXcgUsU2vGgZqfyhkVgT (slug `853dbe02-a87d-4bbb-b9a6-e4bf65aa7298`).
- Para publicar, usa las herramientas de artefactos de Claude (`publish_files` con `slug`) y sube los archivos de `site/`. Primero llama a `list_files`.
- No crees un artefacto nuevo: la app instalada es esta.
- Capacidades declaradas: `db`, `user`, `sample` (con imágenes), `ui` (claims: all) y `desktop`.
- Arriba a la derecha sale el botón "Instalar en el ordenador" (o "Abrir la app" si ya está instalada), solo donde Claude ofrece instalar (`desktop.install.state()`); dentro de la propia app no sale. Alba lo pidió de vuelta el 10 de diciembre.
- Dentro de la app, `desktopSetup()` pone el icono, que es la bola, y llama a `setOptions` siempre con las mismas opciones. Si cambian, la ventana se recarga sin parar.

## Cómo funciona

- **Portada:** oscura, con la bola de píxeles en el centro (`orbFrame`, render por píxel con tramado). Las líneas (`drawWires`) van de la bola a las tarjetas de los agentes.
- **La bola es el orquestador (id `orq`).**
  - Responde con bloques ` ```encargo <id> `.
  - La página los convierte en tarjetas con el botón "Abrir en <agente>".
  - Ese botón abre un chat del agente con el encargo escrito y el material adjunto.
- **Agentes:**
  - `video` → `buxis21/westlabs-video`: plano del reel y encargo para `build.py`.
  - `publi` → `buxis21/publi-westlabs`.
  - `newsletter` → `buxis21/newsletter`.
  - `portadas` → skill `carrusel-instagram-westlabs` (no es un repo): prepara el guion del carrusel y el "Encargo para montar el carrusel", que se hace en una conversación de Claude con la skill. `sync.py` lee su `SKILL.md` de las skills sincronizadas en `~/.claude/plugins`, de `skills/<nombre>` o de `SKILLS_DIR`; si no la encuentra, deja el agente como estaba.
- **Chats:** se guardan con `db` en `data/users/<uid>`. Cada chat es un documento `c_…` y sus mensajes van en `data/users/<uid>/cmsgs/<chatId>`.

## Actualizar las reglas de los agentes

1. Las reglas fijas están en `reglas/`:
   - `comun.md` va delante de todos los agentes.
   - `orquestador.md` son las reglas del orquestador.
2. Pon los repos de los agentes en `repos/<nombre>`. Esta carpeta no se sube al repo; si falta uno, `sync.py` lo clona.
3. Ejecuta `python3 sync.py --pull`. Regenera `site/agentes.json` y `site/agentes/*.md`.
4. Vuelve a publicar `site/` en el artefacto.

## Reglas

- **Este repo es público.** No subas material de clientes. Por ejemplo, `site/ejemplos/igan.json` lleva las transcripciones reales del reel de Igan y está en `.gitignore`; solo vive en el artefacto.
- La página no ejecuta scripts ni envía correos. Lo que haya que ejecutar se entrega como "Encargo para Claude Code".
- Textos de la interfaz en castellano, sin emojis.
- Diseño:
  - Poppins.
  - Navy `#1E355F`, celeste `#6BC3E1`.
  - Portada oscura; chats claros.
  - Letra contenida: Alba pidió un tamaño algo más pequeño.
