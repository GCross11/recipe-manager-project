# Recipe Manager Frontend

A modern, responsive web application for managing your personal recipe collection.

## Quick Start

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Open http://localhost:3000
```

## Features

- 📝 **Create & Edit Recipes** - Full-featured forms with validation
- 🔍 **Browse & Filter** - Grid layout with category filtering
- 📱 **Responsive Design** - Works on all devices
- ⚡ **Real-time Updates** - Instant feedback on all actions
- 🎨 **Modern UI** - Clean design with Tailwind CSS
- 🔄 **Loading States** - Smooth user experience
- ❌ **Error Handling** - User-friendly error messages

## Tech Stack

- **Next.js 16** - React framework with App Router
- **React 19** - Latest React with hooks
- **TypeScript** - Type-safe development
- **Tailwind CSS 4** - Utility-first styling

## Pages

| Route | Description |
|-------|-------------|
| `/` | Recipe list with category filtering |
| `/recipes/new` | Create new recipe form |
| `/recipes/[id]` | View recipe details |
| `/recipes/[id]/edit` | Edit existing recipe |

## Development

See [FRONTEND_GUIDE.md](../FRONTEND_GUIDE.md) for detailed documentation.

### Prerequisites

- Node.js 18+
- Backend API running on http://localhost:8000

### Environment Variables

Create `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Scripts

```bash
npm run dev      # Start development server
npm run build    # Create production build
npm run start    # Start production server
npm run lint     # Run ESLint
```

## Project Structure

```
frontend/
├── app/              # Next.js pages
├── components/       # React components
├── lib/             # API service & types
└── public/          # Static assets
```

## Contributing

1. Follow TypeScript best practices
2. Use existing components when possible
3. Test on mobile and desktop
4. Keep styling consistent

---

Built with ❤️ using Next.js and React
