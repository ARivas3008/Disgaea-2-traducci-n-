# P21-A08 — recuperación y deltas binarios de ANM 9001 (16-12-2026)

Se reconstruyeron localmente los bloques históricos a partir del ANM japonés original autenticado. Los hashes coinciden exactamente con las referencias P19, P20 y A02. A07 conserva el bloque A02. Se generaron dos deltas D2DP1/gzip y se comprobó la aplicación exacta de ambos al bloque A08.

| Bloque | Bytes | SHA-256 |
|---|---:|---|
| P19 | 45900 | 44b7aadc49050eeb420c0345530a92be25955831285408a14dc85de9c65377fc |
| P20 | 61708 | de3755ddfcd43705af8252f681def2f4b126720ec47fdf1657a5db47e25b20c3 |
| A02/A07 | 41404 | 6399dd8a7ac7f66a3e54567d741fa84d8176ea82c40b4fe759e89f3a368f3fad |
| A08 | 38796 | e29bfb7fef2f15347c48b7eaa3a03f1c5c6cc3014e7a5184c593d1bfe69ccca2 |

| Delta | Bytes | SHA-256 |
|---|---:|---|
| P20_DLC_ANM9001_to_A08.d2p.gz | 10262 | b6635a9322c0223083bf4e931c2a156f98f38d59b94eef541f1764621d224785 |
| A07_ISO_ANM9001_to_A08.d2p.gz | 10263 | da1ffe5e057d17de7ec111b6924bbe3c72af66acdd7295b506665f695e77fff0 |

Entrega de desarrollo en conversación: Disgaea2_P21_A08_Deltas_ANM9001.zip, 21522 bytes, SHA-256 d4ede787109e8138926f8f782c9ecafe79005c70eecd3990b39d868f3658a2a1; CRC íntegro y hashes internos comprobados. El ZIP no se ha transferido a GitHub: se publica el generador reproducible y los hashes. La lógica local fue ejecutada; la copia remota del generador aún no se ha ejecutado.

**Alcance:** deltas de un bloque, no de ISO completa ni EDAT completos; no son instalables por sí solos. No hay EXE acumulativo nuevo. La sesión solo dispone de un ZIP JP incompleto (339083264 bytes frente a 404886690 históricos) y de un prefijo autenticable por recurso. Los intentos de recuperar el ZIP P20 FULL y el xdelta de la biblioteca devuelven ausencia de ruta autorizada para bytes. Se necesita recuperar el respaldo P20 FULL y la ISO original íntegra para reconstruir la cadena completa y comprobar todos los hashes. Para los DLC, se requieren además los originales o los 18 EDAT P20 autenticados. A09/A10 siguen siendo diagnósticos; A11 no se ha ejecutado sobre EDAT reales; PPSSPP y Windows no certificados. Sin nueva release.
