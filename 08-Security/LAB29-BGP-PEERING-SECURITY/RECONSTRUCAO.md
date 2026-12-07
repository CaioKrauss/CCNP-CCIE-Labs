# Roteiro reconstruído — não é show run

A CLI histórica comprova os estados e motivos de reset; o snapshot atual comprova a configuração final. Os comandos de geração/limpeza abaixo vêm do roteiro da conversa e do relato do usuário, não de um transcript de execução no R2.

## Limite inicial XR2

```text
router bgp 65000
 neighbor 10.0.24.2
  address-family ipv4 unicast
   maximum-prefix 2 75
```

## R2 — gerar três prefixos de teste

```text
ip route 203.0.113.101 255.255.255.255 Null0
ip route 203.0.113.102 255.255.255.255 Null0
ip route 203.0.113.103 255.255.255.255 Null0
router bgp 65102
 network 203.0.113.101 mask 255.255.255.255
 network 203.0.113.102 mask 255.255.255.255
 network 203.0.113.103 mask 255.255.255.255
```

## Limpeza R2 e recuperação XR2

```text
router bgp 65102
 no network 203.0.113.101 mask 255.255.255.255
 no network 203.0.113.102 mask 255.255.255.255
 no network 203.0.113.103 mask 255.255.255.255
exit
no ip route 203.0.113.101 255.255.255.255 Null0
no ip route 203.0.113.102 255.255.255.255 Null0
no ip route 203.0.113.103 255.255.255.255 Null0
! XR2
router bgp 65000
 neighbor 10.0.24.2
  address-family ipv4 unicast
   maximum-prefix 10 75
```

Após commit e saída do modo configuração no XR2, foi orientado `clear bgp 10.0.24.2`. Esse comando interrompe a sessão; não foi executado durante a coleta de documentação.

## GTSM e autenticação

```text
! XR2
router bgp 65000
 neighbor 10.0.24.2
  ttl-security
  password clear <REDACTED>
! R2
router bgp 65102
 neighbor 10.0.24.1 ttl-security hops 1
 neighbor 10.0.24.1 password 0 <REDACTED>
```

Fornecer a mesma chave localmente nos dois lados; REDACTED é um placeholder. No running XR, o armazenamento aparece como password <REDACTED>
