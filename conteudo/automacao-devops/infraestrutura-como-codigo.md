Infraestrutura como código é descrever servidores, redes, bancos e permissões em arquivos versionados. A vantagem não é digitar menos: é saber **o que existe, por que existe e quem mudou**.

## O que se ganha

- **Repetir.** Criar um ambiente de teste igual ao de produção vira um comando.
- **Revisar.** Abrir uma porta no firewall passa por um pull request, como qualquer código.
- **Recuperar.** Se tudo for perdido, há uma descrição de como refazer.
- **Entender.** O histórico responde "por que esta regra existe?".

## Duas famílias

| | Provisionar | Configurar |
|---|---|---|
| O que faz | cria servidores, redes, bancos | instala e ajusta o que está dentro |
| Exemplos | Terraform, OpenTofu, Pulumi | Ansible, Puppet, Chef |

Com contêineres, a segunda família perdeu espaço: a configuração vai pronta dentro da imagem. Ela continua essencial onde há máquinas de longa duração.

## Terraform em cinco minutos

```hcl
variable "ambiente" {
  type = string
}

resource "aws_s3_bucket" "relatorios" {
  bucket = "exemplo-relatorios-${var.ambiente}"
}

resource "aws_s3_bucket_versioning" "relatorios" {
  bucket = aws_s3_bucket.relatorios.id
  versioning_configuration {
    status = "Enabled"
  }
}
```

A referência `aws_s3_bucket.relatorios.id` diz à ferramenta que o primeiro precisa existir antes. Você não escreve a ordem, ela é deduzida.

```bash
terraform init     # baixa os componentes
terraform plan     # mostra o que faria
terraform apply    # faz, depois de confirmar
```

## O arquivo de estado

O Terraform guarda em um arquivo a relação entre o que está no texto e o que existe na nuvem. Três cuidados:

1. **Guarde fora da sua máquina**, em um armazenamento compartilhado com versões.
2. **Com trava**, para duas pessoas não aplicarem ao mesmo tempo.
3. **Trate como segredo.** Ele costuma conter senhas em texto puro. Nunca vai para o Git.

## Lendo o plano

| Símbolo | Significa |
|---|---|
| `+` | criar |
| `~` | alterar no lugar |
| `-` | destruir |
| `-/+` | destruir e criar outro |

O último é o perigoso. Em um banco de dados, significa perder os dados. Proteja o que não pode sumir:

```hcl
lifecycle {
  prevent_destroy = true
}
```

E leia sempre a linha final. Você esperava uma alteração e o plano diz `14 to destroy`? Pare e descubra o motivo.

## Divergência

Alguém entrou no painel de madrugada e abriu uma porta. O texto não sabe disso. Rode o `plan` uma vez por dia, de forma automática, e avise se houver diferença. Depois decida: ou a mudança vai para o texto, ou é desfeita. Só não pode ficar no limbo.
