# Orquestador de agentes de marketing

Página (artefacto de Claude) para trabajar con los agentes de marketing de Westlabs. Está instalada como app de escritorio.

- **Portada:** fondo azul noche con una bola de píxeles en el centro (el orquestador). De ella salen líneas hacia las tarjetas de cada agente.
- **Orquestador:** se abre al pulsar la bola. Recibe una petición, decide qué agentes la hacen y en qué orden, y prepara un encargo para cada uno. Con "Abrir en <agente>" se abre un chat de ese agente con el encargo escrito y el material adjunto.
- **Agentes:** cada uno tiene sus chats, admite archivos adjuntos y sigue siempre las reglas de su repositorio:
  - Vídeo (`westlabs-video`): plano del reel y encargo para `build.py`.
  - Publicidad (`publi-westlabs`).
  - Newsletter (`newsletter`).
  - Portadas de Instagram: sale de la skill `carrusel-instagram-westlabs`.

Contexto completo de cómo se hizo: `docs/conversacion.md`. Notas para Claude Code: `CLAUDE.md`.

## Cómo está montado

- `reglas/`: reglas fijas de cada agente.
  - `comun.md`: va delante de todos los agentes.
  - `orquestador.md`: reglas del orquestador.
- `sync.py`: lee cada repo en `repos/<nombre>` (lo clona si falta; con `--pull` trae lo último) y genera:
  - `site/agentes.json`: lista de agentes, con el commit del que salen.
  - `site/agentes/<id>.md`: las instrucciones que se mandan a Claude. Juntan reglas, documentación y ejemplos del repo.
  - `site/agentes/orq.md`: el orquestador con el resumen de cada agente.
- `site/`: la página. `index.html` lo tiene todo (portada, bola, chats). `ejemplos/` guarda el reel de ejemplo con material de un cliente; no se sube a este repo porque es público, solo está en el artefacto.

La página no puede leer GitHub en directo, así que, cuando cambien los repos, hay que pasar `sync.py --pull` y volver a publicar `site/`.

Desde la página no se ejecutan scripts ni se envían correos. Cuando hace falta ejecutar algo, el agente acaba con un "Encargo para Claude Code", que se pega en una sesión con ese repo.

Los chats se guardan en la cuenta de Claude de quien usa la página.

## Artefacto

- Orquestador, el que está instalado como app: https://claude.ai/artifact/HTHXcgUsU2vGgZqfyhkVgT
