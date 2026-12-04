# Proveniência e limites das evidências

## Recuperação concluída em 03/12/2026

A primeira leitura resumida da conversa “Análise BGP LU” trouxe somente cinco turnos e nenhum anexo. A abertura da conversa original pelo navegador permitiu recuperar imagens reais e mensagens do usuário com saídas CLI. A ausência na primeira leitura era uma limitação de acesso, não ausência do material enviado.

Conversa de origem: 6b0cfba6-73f0-83e8-8e61-fbdb3779000b. Os identificadores de mensagem estão nos logs para rastreabilidade; a conversa privada não é necessária para consultar os arquivos públicos deste LAB.

| Arquivo | Proveniência |
| --- | --- |
| [BGP summary](evidence/chat-bgp-summary.txt) | ab17df43-4099-4002-bf96-2d17fb14a2c0; sessão ativa antes da criação do serviço |
| [RT1 e xconnect UP](evidence/chat-evpn-control.txt) | cf7882ee-507f-46d4-9bb9-a53ab42018cc; ambos os PEs |
| [Ping 0/5](evidence/chat-ping-r1.txt) | 681a025c-cd43-4bf0-b9a5-b4713846dddd |
| [Contadores EVPN](evidence/chat-evpn-counters.txt) | 21e0d4b7-d1b0-4a8d-835d-8d0a4fa406be |
| [EVPN antes do rewrite](evidence/chat-evpn-before-rewrite.txt) | f5be590e-7e47-43c0-9532-6575327c9c1b |
| [Interfaces e ARP](evidence/chat-access-interfaces.txt) | Três mensagens identificadas no arquivo |
| [ARP R1](images/01-arp-r1.png) | Primeiro anexo Wireshark na sequência do troubleshooting |
| [VLAN 260](images/02-dot1q-vlan260.png) | Segundo anexo, detalhe da tag |
| [ARP filtrado](images/03-arp-filtrado-vlan260.png) | Terceiro anexo; mensagem c8bbaa55-b114-4934-a1ef-f50773ddd01f; ponto de captura corrigido pelo usuário |

Os logs chat-* são transcrições das saídas coladas pelo usuário; os rótulos da interface do chat foram omitidos. Não são uma nova execução. As imagens são cópias binárias dos downloads originais. Os logs *-live-cli.txt, *-history-cli.txt e os quatro .cfg foram coletados diretamente nos consoles EVE-NG em 02/12/2026, 22:56–22:57 America/Sao_Paulo, já no estágio LDP.

## Relatos que não substituem captura bruta

Depois do terceiro print, o usuário corrigiu o enlace e informou ausência de tráfego no core, esclarecendo “o enlace e o xr1 com xr2”; depois informou “blz, confimei entre r2 e xr2 e n tem nada” e “n tem pacote”. Após o teste alternativo LDP, respondeu “msm coisa”. Esses relatos foram preservados como relatos; não foram convertidos em outputs simulados.

## Limites remanescentes

- PCAP/PCAPNG não recuperado; os prints não permitem reexecutar filtros nem provar ausência de todos os pacotes em todos os enlaces.
- Os quatro running-configs completos são do estágio LDP. O estágio EVPN está documentado pelos commits reais e pelas saídas históricas, sem fabricar backup completo retrospectivo.
- CLI identifica IOS XRv Series 6.3.1/PID IOSXRV; template e arquivo de disco do host EVE-NG não foram inspecionados.
- Não houve validação CE–CE bem-sucedida nem comparação com outra plataforma. Controle validado; data plane não validado. Limitação de forwarding do IOS XRv permanece hipótese fundamentada, não causa exclusiva demonstrada.
