const fs = require('node:fs');
const path = require('node:path');
const { test, expect } = require('@playwright/test');

const novoNome = () => `teste-${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const CONVITE = process.env.CODIGO_CONVITE || '';

async function criarConta(page) {
  const nome = novoNome();
  await page.goto('/criar-conta');
  await page.getByLabel('Usuário').fill(nome);
  await page.getByLabel('Senha').fill('senha-de-teste-longa');
  if (CONVITE) await page.getByLabel('Código de convite').fill(CONVITE);
  await page.getByRole('button', { name: 'Criar conta' }).click();
  await expect(page.getByRole('link', { name: nome })).toBeVisible();
  return nome;
}

async function apagarConta(page) {
  page.removeAllListeners('dialog');
  page.on('dialog', (d) => d.accept());
  await page.goto('/conta');
  await page.getByRole('button', { name: 'Apagar minha conta' }).click();
  await expect(page.getByRole('link', { name: 'Entrar' })).toBeVisible();
}

const tela = (page) => page.locator('.xterm-rows');
async function digitar(page, comando) {
  await page.locator('.console').click();
  await page.keyboard.type(`${comando}\n`);
}

async function abrirLab(page, caminho) {
  await page.goto(caminho);
  await page.getByRole('button', { name: 'Iniciar laboratório' }).click();
  await expect(tela(page)).toContainText('aluno@lab', { timeout: 30_000 });
}

test('conclui um curso inteiro e recebe o certificado', async ({ page }) => {
  const nome = await criarConta(page);
  const curso = '/cursos/iam-menor-privilegio';

  await page.goto(`${curso}/como-ler-uma-politica`);
  await page.getByRole('button', { name: 'Concluir e avançar' }).click();
  await expect(page.getByRole('heading', { name: 'Lab: reduza a política' })).toBeVisible();

  await abrirLab(page, `${curso}/reduza-a-politica`);
  await page.getByRole('button', { name: 'Verificar tarefas' }).click();
  await expect(page.getByText('Ainda não está como pedido.')).toHaveCount(4);

  // Digita as soluções no terminal, como um aluno faria.
  await page.locator('details').evaluateAll((ds) => ds.forEach((d) => { d.open = true; }));
  const solucoes = await page.locator('.tarefas details pre code').allTextContents();
  await digitar(page, solucoes[0]);
  await digitar(page, solucoes[3]);
  await digitar(page, 'jq ".Statement | length" ~/politica.json; echo PRONTO-$((40+2))');
  await expect(tela(page)).toContainText('PRONTO-42');
  await page.getByRole('button', { name: 'Verificar tarefas' }).click();
  await expect(page.getByText('Laboratório concluído.')).toBeVisible({ timeout: 20_000 });

  // O trabalho sobrevive a recarregar a página.
  await page.reload();
  await expect(tela(page)).toContainText('PRONTO-42');
  await page.getByRole('button', { name: 'Encerrar' }).click();

  await page.goto(`${curso}/revisao`);
  const gabarito = fs
    .readFileSync(path.join(__dirname, '../conteudo/iam-menor-privilegio/revisao.yaml'), 'utf8')
    .matchAll(/^ +certa: (\d+)/gm);
  let i = 0;
  for (const [, certa] of gabarito) {
    await page.locator('.pergunta').nth(i++).getByRole('radio').nth(Number(certa)).check();
  }
  await page.getByRole('button', { name: 'Corrigir' }).click();
  await expect(page.getByText('Quiz concluído.')).toBeVisible();

  await page.goto(curso);
  await page.getByRole('button', { name: 'Emitir certificado' }).click();
  await expect(page.locator('.certificado')).toContainText(nome);
  await apagarConta(page);
});

test('o ambiente do aluno não alcança a rede nem vira root', async ({ page }) => {
  await criarConta(page);
  await abrirLab(page, '/cursos/linux-na-pratica/organize-o-servidor');
  await digitar(page, 'clear; timeout 3 bash -c "</dev/tcp/1.1.1.1/53" 2>/dev/null && echo REDE-$((1+0)) || echo REDE-$((0+0))');
  await expect(tela(page)).toContainText('REDE-0');
  await digitar(page, 'touch /etc/x 2>/dev/null && echo DISCO-$((1+0)) || echo DISCO-$((0+0))');
  await expect(tela(page)).toContainText('DISCO-0');
  await digitar(page, 'grep -E "^(CapEff|CapPrm)" /proc/self/status | sort -u; echo UID-$(id -u); ls /var/run/docker.sock 2>&1 | grep -c "No such"');
  await expect(tela(page)).toContainText('UID-1000');
  await expect(tela(page)).toContainText('0000000000000000');
  await apagarConta(page);
});

for (const largura of [375, 768, 1366]) {
  test(`páginas públicas sem erro nem rolagem lateral em ${largura}px`, async ({ page }) => {
    const erros = [];
    page.on('pageerror', (e) => erros.push(e.message));
    page.on('console', (m) => {
      // 401 em /api/eu é o esperado para quem não entrou.
      if (m.type() === 'error' && !/401/.test(m.text())) erros.push(m.text());
    });
    await page.setViewportSize({ width: largura, height: 800 });
    for (const url of ['/', '/entrar', '/cursos/sre-fundamentos', '/cursos/sre-fundamentos/slo-e-orcamento',
      '/cursos/sre-fundamentos/servico-fora-do-ar', '/cursos/sre-fundamentos/revisao', '/nao-existe']) {
      await page.goto(url, { waitUntil: 'networkidle' });
      await expect(page.locator('h1')).toBeVisible();
      const sobra = await page.evaluate(
        () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
      );
      expect(sobra, url).toBeLessThanOrEqual(0);
    }
    expect(erros).toEqual([]);
  });
}
