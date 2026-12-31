# Ambiente que cada aluno recebe. Roda sem rede: tudo de que os labs precisam está aqui.
FROM debian:trixie-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      bash bash-completion ca-certificates coreutils curl diffutils file findutils gawk git \
      grep jq less make man-db nano openssh-client openssl procps python3 python3-yaml rsync sed \
      shellcheck sqlite3 tmux tree \
      util-linux vim-tiny \
 && rm -rf /var/lib/apt/lists/* \
 && ln -sf /usr/bin/vim.tiny /usr/local/bin/vim \
 && useradd --create-home --uid 1000 --shell /bin/bash aluno

# Nenhum programa com setuid: o aluno não tem por onde virar root.
RUN find / -xdev -perm /6000 -type f -exec chmod a-s {} +

COPY bashrc /etc/skel/.bashrc
COPY tmux.conf /etc/tmux.conf

ENV LANG=C.UTF-8 TERM=xterm-256color
WORKDIR /home/aluno
CMD ["sleep", "infinity"]
