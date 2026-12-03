# Evidências pendentes e proveniência

## Material recuperado

- Quatro running-configs atuais completos, extraídos entre o cabeçalho da configuração e `end`, com hostname conferido.
- Saídas reais de BGP EVPN, xconnect LDP, interfaces, inventário, versão e targeted LDP.
- Mudanças dos commits XR1 1000000059–1000000063 e XR2 1000000022–1000000026. Elas preservam a criação do AC, BGP EVPN, xconnect EVPN, adição do rewrite e substituição por LDP.
- Resumo dos últimos cinco turnos da conversa de origem, “Análise BGP LU”, ID 6b0cfba6-73f0-83e8-8e61-fbdb3779000b. A ferramenta retornou `hasMore: false`, sem cursor e com lista de anexos vazia. Isso limita a recuperação; não significa que o usuário não enviou imagens anteriormente.

## Material necessário para publicação integral

1. Prints originais do Wireshark, preferencialmente PNG/JPG originais; se disponível, o `.pcap`/`.pcapng`, indicando o enlace capturado e filtros aplicados.
2. Logs históricos completos de `show bgp l2vpn evpn`, `show l2vpn xconnect detail` no estágio EVPN e saída do ping com 0% de sucesso.
3. Se existir, backup completo dos quatro equipamentos no estágio EVPN. Os running-configs atuais foram coletados com sucesso; não é necessário reenviá-los. Os deltas históricos recuperados não substituem um snapshot completo daquele estágio.
4. Nome do template e arquivo de imagem no EVE-NG para complementar a identificação já obtida via CLI (`IOSXRV`, 6.3.1).

## Como os relatos foram usados

O pedido atual informa topologia R1–XR1–XR2–R2, VLAN 260, pings 0%, RT1/xconnect UP, ARP etiquetado e contadores zerados. No histórico acessível, a resposta do usuário “msm coisa” sucede o procedimento alternativo LDP; “n tem pacote” sucede a análise de captura. As mensagens do assistente resumem os resultados anteriores, mas não são logs do equipamento.

Por isso, o README distingue relato histórico, configuração recuperada do equipamento, observação operacional atual e hipótese. Não há imagens fabricadas, saídas CLI simuladas nem configuração EVPN inventada. Não foram criados links para anexos inexistentes. Quando os originais forem recebidos, poderão ser adicionados com hashes e legendas sem substituir ou redesenhar seu conteúdo.
