# LAB 25 — MPLS / SR-MPLS OAM

Coleta em 02/12/2026, 22:31 (America/Sao_Paulo); os consoles registram 03/12/2026, 01:31 UTC. Configurações reais de R1, XR1, XR2 e R2 obtidas por `show running-config` nos consoles EVE-NG. IOS XR 6.3.1 nos XR; IOS 15.2 nos R1/R2.

## Arquivos

- `configs/<roteador>-running.cfg`: configuração ativa completa por roteador.
- `evidence/<roteador>-live-cli.txt`: comandos e saídas da coleta.
- `evidence/historical-oam.txt`: saídas fornecidas pelo usuário na conversa “Análise BGP LU”, antes/durante o failover e na restauração.
- `SHA256SUMS`: integridade das quatro configurações publicadas.

As configurações incluem recursos de laboratórios anteriores; não são um template mínimo. Nenhuma configuração de roteamento foi alterada nesta coleta. Não houve `write memory`, novo commit, reboot ou comparação com startup-config.

## Cenário e comandos

R1 — XR1 — XR2 — R2. Entre XR1 e XR2 há dois enlaces: principal `Gi0/0/0/0`, 10.0.12.1↔10.0.12.2, métrica IS-IS 10; alternativo `Gi0/0/0/2`, 10.0.12.5↔10.0.12.6, métrica 100. Loopbacks XR1/XR2: 1.1.1.1/32 e 2.2.2.2/32. Ambos têm `mpls oam` na configuração coletada.

XR1:

```text
show running-config
show route 2.2.2.2/32
show ipv4 interface brief
show isis adjacency
ping sr-mpls 2.2.2.2/32
traceroute sr-mpls 2.2.2.2/32
```

XR2: mesmos comandos, usando `1.1.1.1/32` como destino. R1/R2: `show running-config` e `show ip interface brief`.

## Resultados comprovados

| Etapa | Resultado |
| --- | --- |
| Histórico: ping SR-MPLS XR1→XR2 e XR2→XR1 | 5/5 em ambos; RTT médio 2 ms e 1 ms |
| Histórico: traceroute pelo principal | Sucesso nos dois sentidos; um salto, `implicit-null`, MRU 1500 |
| Histórico: caminho alternativo no XR1 | Rota IS-IS SR via 10.0.12.6, Gi0/0/0/2, métrica 100 |
| Histórico: OAM no alternativo | Traceroute 10.0.12.5→10.0.12.6, sucesso, 10 ms |
| Histórico: restauração | `no shutdown` + `commit` na Gi0/0/0/0 do XR1; syslog Up |
| Coleta atual: principal restaurado | Gi0/0/0/0 Up/Up nos dois XR; adjacências IS-IS Up |
| Coleta atual: rota primária | Métrica 10 via Gi0/0/0/0 nos dois sentidos; XR1 também lista backup Local-LFA via Gi0/0/0/2 |
| Coleta atual: ping SR-MPLS | 5/5 nos dois sentidos; RTT min/médio/máx 1/2/10 ms |
| Coleta atual: traceroute | Principal em ambos; XR1→XR2 10 ms, XR2→XR1 1 ms; `implicit-null` |

## Restauração do link principal

Comandos já executados pelo usuário no teste histórico, reproduzidos aqui para consulta:

```text
configure
interface GigabitEthernet0/0/0/0
 no shutdown
commit
end
```

A coleta atual fecha a verificação que faltava após a restauração: rota primária, interfaces, adjacências e OAM confirmados. Não foi provocada nova falha.

## Revisão rápida e limites

- Na legenda do equipamento, `!` indica sucesso, `Q` requisição não enviada e `.` timeout.
- O teste deste lab usa `ping sr-mpls` e `traceroute sr-mpls` para as loopbacks SR. `implicit-null` aparece no resultado de um salto; isso não representa uma pilha de labels em um backbone multissalto.
- MRU 1500 foi reportado pelo traceroute; não foi realizado ensaio de MTU máxima.
- O histórico demonstra mudança de caminho e OAM funcional no alternativo. Não mede tempo de convergência, perda durante a comutação nem prova reparo TI-LFA em ação.
- R1/R2 tiveram configurações e interfaces coletadas; testes OAM desta entrega estão restritos a XR1↔XR2. Persistência após reboot não foi verificada.

