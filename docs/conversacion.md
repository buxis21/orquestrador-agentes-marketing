# Conversación de origen (diciembre de 2026)

Resumen de la sesión de Claude Code en la que se creó este orquestador, para seguir desde aquí.

## Lo que pidió Alba, en orden

1. Un artefacto que se conecte por detrás a sus agentes de GitHub, con chats en los que se puedan adjuntar archivos.
2. Empezar por el creador de vídeos (`westlabs-video`) y después por el de portadas de Instagram.
3. Orquestar varios agentes, no solo uno. Cada agente está entrenado para hacer siempre lo mismo de la misma forma.
4. El panel "coordinador que reparte" no le gustó. Pidió algo general: elegir un agente, entrar, hacerle peticiones y ver sus chats. Todo vinculado a GitHub, con colores claros y sencillos.
5. Instalarlo en su ordenador. Ya lo tiene instalado.
6. Los agentes serán de marketing. Quería en el centro una bola en 3D hecha de píxeles, inspirada en un anuncio con una esfera brillante y herramientas conectadas alrededor, y que los agentes salieran de ella. Pidió un repo nuevo para el orquestador.
7. Quitar el botón de instalar.
8. Migrar la conversación a este repo.
9. Letra algo más pequeña en todos los apartados.

## Lo que se ha hecho

- Primera versión: director de montaje solo para vídeo.
- Segunda: panel coordinador (descartado).
- Tercera: espacio claro de agentes con chats ("Agentes Westlabs"), instalado como app.
- Versión actual: orquestador de marketing, publicado en el mismo artefacto que la app instalada:
  - Portada oscura con bola de píxeles (render 120×120 con luz, anillo, cuadrícula que gira y tramado).
  - Tarjetas de cristal unidas a la bola con líneas de píxeles.
  - El orquestador reparte las peticiones entre los agentes.
  - Chats por agente, con adjuntos.
- `sync.py` copia las reglas y la documentación de cada repo en la página, con el commit del que salen.
- Las pruebas se hicieron con Playwright, con Claude simulado, en escritorio y en móvil.

## Decisiones

- **Agentes de marketing:** Vídeo, Publicidad, Newsletter y Portadas de Instagram.
- **Correos de formaciones** queda fuera por no ser de marketing. Sus chats antiguos siguen guardados, pero no se muestran.
- **Límites de la página:** no puede leer GitHub en directo ni ejecutar scripts. Por eso existe `sync.py`, y el "Encargo para Claude Code" sirve para lo que haya que ejecutar.
- **Correos:** nunca se envían; como mucho se deja un borrador en Gmail, desde Claude Code.
- **Diseño de la bola:** solo los colores de Westlabs, sin logos ni marcas del anuncio de referencia.

## Pendiente

- Hecho (10 dic): el agente de Portadas de Instagram sale de la skill `carrusel-instagram-westlabs`. Hace la fase de texto (preguntas y guion) y deja el encargo para montar el carrusel con la skill en Claude. Si Alba lo tenía en otro sitio, se cambia en `sync.py` y `reglas/portadas.md`.
- Decidir si se borra el artefacto duplicado del orquestador (https://claude.ai/artifact/XAfErdpZuTjiikk1oUfHCq), creado antes de pasar el diseño a la app instalada.
- Opcional: una tarea programada que pase `sync.py --pull` y vuelva a publicar cada noche.
