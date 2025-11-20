
# Recipe Manager Frontend Guide

## Overview

The Recipe Manager frontend is built with:
- **Next.js 16** (App Router)
- **React 19**
- **TypeScript**
- **Tailwind CSS 4**

## Features Implemented

### Pages

1. **Home Page (`/`)** - Recipe list with grid layout
   - Displays all recipes in a responsive grid
   - Category filter buttons
   - Empty state with call-to-action
   - Loading states

2. **Recipe Detail Page (`/recipes/[id]`)** - Full recipe view
   - Complete recipe information
   - Ingredients list
   - Step-by-step instructions
   - Metadata (prep time, cook time, servings)
   - Edit and delete buttons

3. **Create Recipe Page (`/recipes/new`)** - Add new recipes
   - Comprehensive form for all recipe fields
   - Dynamic ingredient management
   - Category selection
   - Form validation

4. **Edit Recipe Page (`/recipes/[id]/edit`)** - Update existing recipes
   - Pre-filled form with existing data
   - Same interface as create page
   - Updates recipe in place

### Components

#### Core UI Components
- **`Button.tsx`** - Reusable button with variants (primary, secondary, danger)
- **`Loading.tsx`** - Loading spinner and full-page loading state
- **`ErrorMessage.tsx`** - Error display with retry functionality
- **`RecipeCard.tsx`** - Recipe card for grid display
- **`Navbar.tsx`** - Navigation bar with active state
- **`RecipeForm.tsx`** - Comprehensive form for creating/editing recipes

### API Integration

#### API Service Layer (`lib/api.ts`)
- Centralized API calls
- Error handling
- Type-safe requests
- Endpoints:
  - `getRecipes(categoryId?)` - List recipes
  - `getRecipe(id)` - Get single recipe
  - `createRecipe(data)` - Create new recipe
  - `updateRecipe(id, data)` - Update recipe
  - `deleteRecipe(id)` - Delete recipe
  - `getCategories()` - List categories
  - `createCategory(data)` - Create category

#### TypeScript Types (`lib/types.ts`)
- `Recipe` - Full recipe with ingredients
- `RecipeListItem` - Recipe without ingredients (for list view)
- `Category` - Recipe category
- `Ingredient` - Recipe ingredient
- `RecipeFormData` - Form submission data
- `ApiError` - Error response

## Getting Started

### Prerequisites

- Node.js 18+ installed
- Backend API running on http://localhost:8000
- PostgreSQL database running

### Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies (if not already done):
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

4. Open your browser to http://localhost:3000

### Environment Variables

Create a `.env.local` file in the `frontend` directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Usage Guide

### Creating a Recipe

1. Click "Create Recipe" in the navigation bar
2. Fill in the basic information:
   - Title (required)
   - Description (optional)
   - Prep time, cook time, servings
3. Select categories by clicking the category buttons
4. Add ingredients:
   - Click "Add Ingredient" to add more rows
   - Fill in name, amount, and unit
   - Click trash icon to remove ingredients
5. Write step-by-step instructions
6. Click "Create Recipe" to save

### Viewing Recipes

1. The home page displays all recipes in a grid
2. Use category filter buttons to filter by category
3. Click on any recipe card to view full details

### Editing a Recipe

1. Open a recipe detail page
2. Click "Edit Recipe" button
3. Update any fields
4. Click "Update Recipe" to save changes

### Deleting a Recipe

1. Open a recipe detail page
2. Click "Delete Recipe" button
3. Confirm the deletion in the dialog

## UI/UX Features

### Loading States
- Spinner animations during API calls
- Loading messages for user feedback
- Disabled buttons during form submission

### Error Handling
- User-friendly error messages
- Retry functionality for failed requests
- Form validation errors
- Network error handling

### Responsive Design
- Mobile-friendly navigation
- Responsive grid layouts
- Touch-friendly buttons and interactions
- Optimized for all screen sizes

### Visual Design
- Clean, modern interface
- Indigo/purple color scheme
- Smooth transitions and animations
- Card-based layouts
- Consistent spacing and typography

## Component Details

### RecipeCard
- Displays recipe title, description, categories
- Shows prep/cook time and servings
- Gradient header for visual appeal
- Hover effects for interactivity

### RecipeForm
- Reusable for create and edit operations
- Dynamic ingredient list management
- Category multi-select
- Real-time form state management
- Validation and error display

### Navbar
- Active link highlighting
- Responsive mobile menu button
- Logo and branding
- Smooth navigation

## API Integration Details

### Request Flow
1. User triggers action (e.g., click "Create Recipe")
2. Component calls API service method
3. API service makes fetch request to backend
4. Response is parsed and validated
5. Success: Component updates state and UI
6. Error: Error message displayed with retry option

### Error Handling
- Network errors caught and displayed
- 404 errors show "Not Found" message
- 400/422 errors show validation messages
- 500 errors show generic error message
- All errors provide retry functionality

## File Structure

```
frontend/
├── app/
│   ├── layout.tsx              # Root layout with navbar
│   ├── page.tsx                # Home page (recipe list)
│   ├── globals.css             # Global styles
│   └── recipes/
│       ├── new/
│       │   └── page.tsx        # Create recipe page
│       └── [id]/
│           ├── page.tsx        # Recipe detail page
│           └── edit/
│               └── page.tsx    # Edit recipe page
├── components/
│   ├── Button.tsx
│   ├── ErrorMessage.tsx
│   ├── Loading.tsx
│   ├── Navbar.tsx
│   ├── RecipeCard.tsx
│   └── RecipeForm.tsx
├── lib/
│   ├── api.ts                  # API service layer
│   └── types.ts                # TypeScript types
└── public/                     # Static assets
```

## Development Tips

### Adding New Features

1. **New API Endpoint**
   - Add method to `lib/api.ts`
   - Add/update types in `lib/types.ts`
   - Use in components with error handling

2. **New Component**
   - Create in `components/` directory
   - Use TypeScript for props
   - Follow existing patterns for styling
   - Export from component file

3. **New Page**
   - Create in `app/` directory
   - Use `'use client'` if using hooks
   - Import and use existing components
   - Add to navigation if needed

### Styling Guidelines

- Use Tailwind CSS utility classes
- Follow existing color scheme (indigo/purple)
- Maintain consistent spacing (4, 6, 8 units)
- Use transitions for interactive elements
- Test on mobile and desktop

### State Management

- Use React hooks (`useState`, `useEffect`)
- Keep state close to where it's used
- Use prop drilling for simple cases
- Consider Context API for complex state

## Testing

### Manual Testing Checklist

- [ ] Create a recipe with all fields
- [ ] Create a recipe with minimal fields
- [ ] View recipe list
- [ ] Filter recipes by category
- [ ] View recipe details
- [ ] Edit a recipe
- [ ] Delete a recipe
- [ ] Test error states (disconnect backend)
- [ ] Test loading states
- [ ] Test on mobile viewport
- [ ] Test navigation between pages

### Common Issues

**"Failed to load recipes"**
- Check backend is running on port 8000
- Check database is running
- Check CORS configuration

**Blank page**
- Check browser console for errors
- Check Next.js dev server is running
- Check file paths and imports

**TypeScript errors**
- Run `npm run build` to check for type errors
- Check all imports are correct
- Verify types match API responses

## Production Build

To create a production build:

```bash
npm run build
npm run start
```

The app will be optimized and ready for deployment.

## Next Steps

Potential enhancements:
- Add image upload for recipes
- Implement search functionality
- Add user authentication
- Create recipe collections/favorites
- Add print-friendly recipe view
- Implement recipe sharing
- Add nutritional information
- Create shopping list from recipe

---

**Last Updated:** November 15, 2025
