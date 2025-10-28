# 🎨 TEEO Frontend

Interface moderna e responsiva desenvolvida em React + TypeScript para o sistema de gestão da TEEO.

---

## 📋 Índice

- [Pré-requisitos](#-pré-requisitos)
- [Instalação](#-instalação)
- [Executar o Projeto](#-executar-o-projeto)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Funcionalidades](#-funcionalidades)
- [Fluxos de Navegação](#-fluxos-de-navegação)
- [Componentes](#-componentes)
- [Configuração](#-configuração)

---

## 🎯 Pré-requisitos

Antes de começar, certifique-se de ter instalado:

- **Node.js 18+** ([Download](https://nodejs.org/))
- **npm** (instalado automaticamente com Node.js)

### Verificar Instalação

```bash
node --version
npm --version
```

---

## 📦 Instalação

### 1. Clonar o Repositório

```bash
git clone https://github.com/nuven-teeo/teeo-sw.git
cd teeo-sw/frontend
```

### 2. Instalar Dependências

```bash
npm install
```

Isso instalará todas as dependências necessárias:
- React 18
- TypeScript
- Tailwind CSS
- React Icons
- Vite

---

## 🚀 Executar o Projeto

### Modo Desenvolvimento

```bash
npm run dev
```

O projeto estará disponível em:
- **URL Local:** http://localhost:5173
- **Hot Reload:** Ativado (mudanças refletem automaticamente)

### Build para Produção

```bash
npm run build
```

O build será gerado na pasta `dist/`.

### Preview do Build

```bash
npm run preview
```

Serve o build de produção localmente para testar.

---

## 📁 Estrutura do Projeto

```
frontend/
├── public/                    # Arquivos estáticos
│   ├── MELCE_LOGO.png        # Logo da empresa
│   ├── Mask group.png         # Imagem de login
│   └── first-acess.png        # Imagem de primeiro acesso
├── src/
│   ├── components/            # Componentes React
│   │   ├── login/             # Tela de login
│   │   │   ├── LoginCard.tsx          # Card principal
│   │   │   ├── LoginForm.tsx          # Formulário de login
│   │   │   └── SideImage.tsx          # Imagem lateral
│   │   ├── first-access/      # Primeiro acesso
│   │   │   ├── FirstAccessCard.tsx   # Card principal
│   │   │   ├── PasswordForm.tsx      # Formulário de senha
│   │   │   └── SuccessState.tsx      # Estado de sucesso
│   │   └── forgot-password/   # Recuperação de senha
│   │       ├── ForgotPasswordCard.tsx
│   │       ├── ForgotPasswordForm.tsx
│   │       ├── email-verification/
│   │       │   └── EmailVerificationCard.tsx
│   │       └── password-reset/
│   │           └── PasswordResetCard.tsx
│   ├── config/
│   │   └── api.ts             # Configuração da API
│   ├── App.tsx                # Componente raiz
│   ├── index.css              # Estilos globais
│   └── main.tsx               # Entry point
├── package.json               # Dependências
├── tailwind.config.js         # Configuração do Tailwind
├── vite.config.ts             # Configuração do Vite
└── tsconfig.json              # Configuração do TypeScript
```

---

## 🎯 Funcionalidades

### 1. **Login** 
Sistema de autenticação unificado para admin e cliente.

- **Campos:** Email e Senha
- **Botão:** "Lembrar acesso" (salva email)
- **Link:** "Esqueci minha senha"
- **Validação:** Em tempo real
- **Feedback Visual:**
  - Campos ficam verdes quando válidos
  - Erros aparecem abaixo dos campos
  - Mensagens de erro específicas

### 2. **Primeiro Acesso (First Access)**
Definição de senha para novos usuários.

- **Banner de Sucesso:** "E-mail validado!" (topo direito, 5s)
- **Validação de Senha:**
  - Mínimo 8 caracteres
  - 1 letra (maiúscula ou minúscula)
  - 1 número
  - 1 caractere especial
- **Feedback:** Círculos verdes com ✓ quando requisito é atendido
- **Estado de Sucesso:** Card centralizado após definição

### 3. **Esqueci Minha Senha**
Solicitação de código de recuperação.

- **Campo:** Email
- **Banner:** "Código enviado!" (auto-hide 5s)
- **Validação:** Verifica se email existe
- **Segurança:** Não revela se email existe ou não

### 4. **Verificação de Email**
Digitação de código de 6 caracteres.

- **6 Campos:** Um para cada caractere
- **Auto-focus:** Muda automaticamente para próximo campo
- **Validação:** Aceita letras (convertidas para maiúsculas) e números
- **Botão:** "Reenviar código" (habilitado apenas quando expirado)
- **Banner:** "Código enviado!" permanece por 5s

### 5. **Redefinição de Senha**
Criação de nova senha.

- **2 Campos:** Nova senha e confirmação
- **Mesma Validação:** Do primeiro acesso
- **Botão:** "Redefinir Senha"
- **Sucesso:** Redireciona para login

---

## 🔄 Fluxos de Navegação

### **Fluxo de Login**

```
Login → (Sucesso) → First Access (se novo usuário)
                  → Dashboard (se usuário existente)
```

### **Fluxo de Recuperação de Senha**

```
Login → "Esqueci minha senha"
     → Forgot Password (banner "Código enviado!")
     → Email Verification (banner continua)
     → Password Reset
     → Volta para Login
```

### **Fluxo de Primeiro Acesso**

```
Login (com token) → First Access
                 → Banner "E-mail validado!"
                 → Define senha
                 → Card de sucesso
                 → Volta para Login
```

---

## 🧩 Componentes Principais

### **LoginCard**
Card principal da tela de login com formulário e imagem lateral.

### **FirstAccessCard**
Gerencia o fluxo de primeiro acesso:
- Step 1: PasswordForm (definir senha)
- Step 2: SuccessState (confirmação)
- Banner de sucesso no topo direito

### **ForgotPasswordCard**
Solicita email para reset, mostra banner de sucesso.

### **EmailVerificationCard**
Campos para código de 6 dígitos, banner de sucesso persistente.

### **PasswordResetCard**
Formulário para nova senha com confirmação.

---

## 🎨 Design System

### **Cores**
```css
--primary-blue: #2386fa        /* Azul principal */
--toggle-green: #16b910        /* Verde de toggle */
--toggle-gray: #6b7280         /* Cinza de toggle */
--text-primary: #1f2937        /* Texto primário */
--text-secondary: #6b7280      /* Texto secundário */
--bg-white: #ffffff            /* Fundo branco */
--bg-gray-light: #f9fafb      /* Fundo cinza claro */
```

### **Gradientes de Fundo**
```css
.bg-complex-gradient {
  /* Base: Bege (esquerda) → Azul (direita) */
  /* Overlay: Azul (top-left) → Transparente (meio) → Bege (bottom-right) */
}
```

### **Tipografia**
- **Fonte:** Inter (sans-serif)
- **Tamanhos:** text-xs, sm, base, lg, xl, 2xl, 3xl
- **Pesos:** light, normal, medium, bold

### **Espaçamento**
- **Padding:** p-2, p-4, p-6, p-8, px-16
- **Margin:** m-4, mb-8, gap-3, gap-6
- **Gap:** gap-2, gap-3, gap-4, gap-6

---

## ⚙️ Configuração

### **Variáveis de Ambiente**

Crie um arquivo `.env` na raiz do frontend:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

### **API Configuration**

A configuração da API está em `src/config/api.ts`:

```typescript
const API_BASE_URL = 'http://localhost:8000/api/v1';

export const api = {
  login(email, password),
  changePassword(newPassword),
  forgotPassword(email),
  verifyResetCode(code),
  resetPasswordCode(code, newPassword),
  // ... outros métodos
};
```

---

## 🧪 Testando a Aplicação

### **Credenciais de Teste**

#### Administrador
```
Email: admin@teeo.com
Senha: Admin@TEEO123
```

#### Cliente
```
Email: cliente@gmail.com
Senha: cliente@TEEO123
```

### **Cenários de Teste**

#### Login Bem-sucedido
1. Digite email e senha válidos
2. Clique em "Fazer Login"
3. Verifique redirecionamento

#### Primeiro Acesso
1. Login com conta que precisa definir senha
2. Defina nova senha atendendo aos requisitos
3. Veja card de sucesso centralizado

#### Recuperação de Senha
1. Clique em "Esqueci minha senha"
2. Digite email cadastrado
3. Veja banner "Código enviado!"
4. Digite código de 6 dígitos
5. Redefina senha

---

## 🛠️ Tecnologias

| Tecnologia | Versão | Uso |
|------------|--------|-----|
| React | 18+ | Framework UI |
| TypeScript | 5+ | Tipagem estática |
| Vite | 5+ | Build tool |
| Tailwind CSS | 3+ | Estilização |
| React Icons | 4+ | Ícones (Feather) |

---

## 📱 Responsividade

O layout é **responsivo** com breakpoints:

```css
sm:  640px   /* Tablets pequenos */
md:  768px   /* Tablets */
lg:  1024px  /* Laptops */
xl:  1280px  /* Desktops */
2xl: 1536px  /* Telas grandes */
```

### **Estratégia**

- **Mobile First:** Design pensado para mobile
- **Fluido:** Elementos se adaptam ao espaço disponível
- **Breakpoints:** Mudanças em pontos estratégicos
- **Grid/Flex:** Layout flexível

---

## 🎯 Requisitos de Senha

### **Validação**

- ✅ Mínimo **8 caracteres**
- ✅ Pelo menos **1 letra** (a-z, A-Z)
- ✅ Pelo menos **1 número** (0-9)
- ✅ Pelo menos **1 caractere especial** (!@#$%^&*...)

### **Feedback Visual**

- ⚠️ Círculo amarelo: Campo não validado
- ❌ X vermelha: Requisito não atendido
- ✅ Check verde: Requisito atendido

---

## 🔧 Scripts Disponíveis

```bash
# Desenvolvimento
npm run dev          # Inicia servidor de dev com hot reload

# Build
npm run build        # Cria build de produção

# Preview
npm run preview      # Serve build de produção localmente

# Linting
npm run lint         # Verifica erros de lint

# Type Checking
npm run type-check   # Verifica tipos TypeScript
```

---

## 🐛 Troubleshooting

### **Erro: "Cannot find module"**

```bash
rm -rf node_modules package-lock.json
npm install
```

### **Erro: "Port 5173 already in use"**

O Vite usa porta 5173 por padrão. Para usar outra:

```bash
npm run dev -- --port 3000
```

### **Erro: "Failed to fetch"**

Verifique se o backend está rodando em http://localhost:8000

---

## 📝 Notas de Desenvolvimento

### **Estados Gerenciados**

- ✅ Loading states nos botões
- ✅ Error states nos formulários
- ✅ Success states com feedback visual
- ✅ Validação em tempo real

### **Persistência**

- ✅ LocalStorage para email lembrado
- ✅ LocalStorage para token JWT
- ✅ SessionStorage para dados temporários

### **Acessibilidade**

- ✅ Labels em todos os campos
- ✅ ARIA attributes
- ✅ Navegação por teclado
- ✅ Focus states visíveis

---

## 🚀 Deploy

### **Build para Produção**

```bash
npm run build
```

Isso gera a pasta `dist/` com os arquivos otimizados.

### **Servir Build**

Use qualquer servidor HTTP estático:
- Nginx
- Apache
- Netlify
- Vercel
- GitHub Pages

---

## 🤝 Contribuindo

1. Fork o repositório
2. Crie uma branch (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

---

## 📄 Licença

Este projeto é proprietário da TEEO.

---

## 👨‍💻 Desenvolvedor

Desenvolvido por **Lab NUVEN ☁️**
