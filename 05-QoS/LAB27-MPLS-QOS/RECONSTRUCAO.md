# Roteiro reconstruído — não é show run coletado

Comandos reorganizados a partir das sugestões da conversa e dos objetos confirmados nos outputs/configuração atual. Não executar automaticamente. A policy XR falhou na aplicação; a IOS não comprovou remarcação dos pings locais.

## XR1 — tentativa histórica que falhou

```text
configure
class-map match-any LAB27-VOICE
 match dscp ef
 end-class-map
class-map match-any LAB27-BE
 match dscp default
 end-class-map
policy-map LAB27-QOS
 class LAB27-VOICE
  set mpls experimental imposition 5
 class LAB27-BE
  set mpls experimental imposition 0
 class class-default
  set mpls experimental imposition 0
 end-policy-map
commit
interface GigabitEthernet0/0/0/1
 service-policy input LAB27-QOS
commit
show configuration failed
```

A última aplicação foi rejeitada por NetIO. O roteiro não indica sucesso de forwarding. Outra tentativa, `policy-map LAB27-DSCP-TEST / class class-default / set dscp ef`, também falhou ao vincular à mesma interface.

## R1 — recorte organizado da configuração atual

```text
ip access-list extended LAB27-VOICE-TRAFFIC
 permit icmp host 3.3.3.3 host 4.4.4.4
class-map match-any LAB27-VOICE
 match ip dscp ef
 match access-group name LAB27-VOICE-TRAFFIC
policy-map LAB27-MARK-DSCP
 class LAB27-VOICE
  set ip dscp ef
 class class-default
  set ip dscp default
interface FastEthernet0/0
 service-policy output LAB27-MARK-DSCP
```

No R2, inverter origem/destino da ACL. Sua classe LAB27-VOICE contém apenas o match da ACL no snapshot atual. A policy LAB27-MPLS definida no R1 não está associada à interface.

## Ping estendido — reconstrução do procedimento

Escolher protocolo ip, destino 4.4.4.4, extended commands y, origem 3.3.3.3, ToS 184 e sweep n. O recorte real confirma o campo ToS 184; o restante deste diálogo é um roteiro, não transcrição. Para o retorno, inverter origem e destino. A evidência observada está nos prints originais.
