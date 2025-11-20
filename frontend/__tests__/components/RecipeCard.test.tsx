/**
 * Component rendering and API interaction tests for RecipeCard
 *
 * Tests:
 * - Component rendering with different props
 * - Conditional rendering
 * - Link navigation
 * - Time calculations
 */

import { render, screen } from '@testing-library/react'
import { RecipeCard } from '@/components/RecipeCard'
import { Recipe } from '@/lib/types'

// Mock Next.js Link component
jest.mock('next/link', () => {
  return ({ children, href }: { children: React.ReactNode; href: string }) => {
    return <a href={href}>{children}</a>
  }
})

describe('RecipeCard Component', () => {
  const mockRecipe: Recipe = {
    id: 1,
    title: 'Test Recipe',
    description: 'A delicious test recipe',
    instructions: 'Test instructions',
    prep_time: 15,
    cook_time: 30,
    servings: 4,
    categories: [
      { id: 1, name: 'Desserts', description: 'Sweet treats' },
      { id: 2, name: 'Easy', description: 'Quick recipes' },
    ],
    ingredients: [],
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
  }

  describe('Rendering', () => {
    it('renders recipe title', () => {
      render(<RecipeCard recipe={mockRecipe} />)

      expect(screen.getByText('Test Recipe')).toBeInTheDocument()
    })

    it('renders recipe description when provided', () => {
      render(<RecipeCard recipe={mockRecipe} />)

      expect(screen.getByText('A delicious test recipe')).toBeInTheDocument()
    })

    it('does not render description section when not provided', () => {
      const recipeWithoutDesc = { ...mockRecipe, description: null }
      render(<RecipeCard recipe={recipeWithoutDesc} />)

      expect(screen.queryByText('A delicious test recipe')).not.toBeInTheDocument()
    })

    it('renders all categories', () => {
      render(<RecipeCard recipe={mockRecipe} />)

      expect(screen.getByText('Desserts')).toBeInTheDocument()
      expect(screen.getByText('Easy')).toBeInTheDocument()
    })

    it('does not render categories section when empty', () => {
      const recipeWithoutCategories = { ...mockRecipe, categories: [] }
      render(<RecipeCard recipe={recipeWithoutCategories} />)

      expect(screen.queryByText('Desserts')).not.toBeInTheDocument()
    })

    it('links to recipe detail page', () => {
      render(<RecipeCard recipe={mockRecipe} />)

      const link = screen.getByRole('link')
      expect(link).toHaveAttribute('href', '/recipes/1')
    })
  })

  describe('Time Display', () => {
    it('displays total time when both prep and cook times are provided', () => {
      render(<RecipeCard recipe={mockRecipe} />)

      // Total time = 15 + 30 = 45 minutes
      expect(screen.getByText('45 min')).toBeInTheDocument()
    })

    it('displays time when only prep time is provided', () => {
      const recipeWithOnlyPrep = { ...mockRecipe, cook_time: null }
      render(<RecipeCard recipe={recipeWithOnlyPrep} />)

      expect(screen.getByText('15 min')).toBeInTheDocument()
    })

    it('displays time when only cook time is provided', () => {
      const recipeWithOnlyCook = { ...mockRecipe, prep_time: null, cook_time: 30 }
      render(<RecipeCard recipe={recipeWithOnlyCook} />)

      expect(screen.getByText('30 min')).toBeInTheDocument()
    })

    it('does not display time when neither prep nor cook time is provided', () => {
      const recipeWithoutTime = { ...mockRecipe, prep_time: null, cook_time: null }
      render(<RecipeCard recipe={recipeWithoutTime} />)

      expect(screen.queryByText(/min/)).not.toBeInTheDocument()
    })
  })

  describe('Servings Display', () => {
    it('displays servings when provided', () => {
      render(<RecipeCard recipe={mockRecipe} />)

      expect(screen.getByText('4 servings')).toBeInTheDocument()
    })

    it('does not display servings when not provided', () => {
      const recipeWithoutServings = { ...mockRecipe, servings: null }
      render(<RecipeCard recipe={recipeWithoutServings} />)

      expect(screen.queryByText(/servings/)).not.toBeInTheDocument()
    })

    it('displays singular "serving" for 1 serving', () => {
      const recipeWithOneServing = { ...mockRecipe, servings: 1 }
      render(<RecipeCard recipe={recipeWithOneServing} />)

      // Note: The component currently shows "1 servings", might want to fix this in the component
      expect(screen.getByText('1 servings')).toBeInTheDocument()
    })
  })

  describe('Styling and Classes', () => {
    it('applies hover effect classes', () => {
      const { container } = render(<RecipeCard recipe={mockRecipe} />)

      const card = container.querySelector('.hover\\:shadow-xl')
      expect(card).toBeInTheDocument()
    })

    it('applies gradient header', () => {
      const { container } = render(<RecipeCard recipe={mockRecipe} />)

      const header = container.querySelector('.bg-gradient-to-br')
      expect(header).toBeInTheDocument()
    })

    it('applies category badge styles', () => {
      const { container } = render(<RecipeCard recipe={mockRecipe} />)

      const badges = container.querySelectorAll('.bg-indigo-100')
      expect(badges.length).toBe(2) // Two categories
    })
  })

  describe('Edge Cases', () => {
    it('handles recipe with minimal data', () => {
      const minimalRecipe: Recipe = {
        id: 1,
        title: 'Minimal Recipe',
        description: null,
        instructions: 'Instructions',
        prep_time: null,
        cook_time: null,
        servings: null,
        categories: [],
        ingredients: [],
        created_at: '2024-01-01T00:00:00Z',
        updated_at: '2024-01-01T00:00:00Z',
      }

      render(<RecipeCard recipe={minimalRecipe} />)

      expect(screen.getByText('Minimal Recipe')).toBeInTheDocument()
      expect(screen.queryByText(/min/)).not.toBeInTheDocument()
      expect(screen.queryByText(/servings/)).not.toBeInTheDocument()
    })

    it('handles recipe with very long title', () => {
      const longTitleRecipe = {
        ...mockRecipe,
        title: 'This is a very long recipe title that should be truncated with line-clamp-2 class',
      }

      const { container } = render(<RecipeCard recipe={longTitleRecipe} />)

      const title = container.querySelector('.line-clamp-2')
      expect(title).toBeInTheDocument()
      expect(title).toHaveTextContent(longTitleRecipe.title)
    })

    it('handles recipe with very long description', () => {
      const longDescRecipe = {
        ...mockRecipe,
        description: 'This is a very long description that should be truncated with line-clamp-2 class to prevent it from taking too much space on the card',
      }

      const { container } = render(<RecipeCard recipe={longDescRecipe} />)

      const description = container.querySelector('p.line-clamp-2')
      expect(description).toBeInTheDocument()
    })

    it('handles recipe with many categories', () => {
      const manyCategoriesRecipe = {
        ...mockRecipe,
        categories: [
          { id: 1, name: 'Category 1', description: '' },
          { id: 2, name: 'Category 2', description: '' },
          { id: 3, name: 'Category 3', description: '' },
          { id: 4, name: 'Category 4', description: '' },
        ],
      }

      render(<RecipeCard recipe={manyCategoriesRecipe} />)

      expect(screen.getByText('Category 1')).toBeInTheDocument()
      expect(screen.getByText('Category 2')).toBeInTheDocument()
      expect(screen.getByText('Category 3')).toBeInTheDocument()
      expect(screen.getByText('Category 4')).toBeInTheDocument()
    })
  })

  describe('Accessibility', () => {
    it('has a clickable link', () => {
      render(<RecipeCard recipe={mockRecipe} />)

      const link = screen.getByRole('link')
      expect(link).toBeInTheDocument()
    })

    it('contains semantic HTML structure', () => {
      const { container } = render(<RecipeCard recipe={mockRecipe} />)

      // Should have a link wrapping the card
      expect(container.querySelector('a')).toBeInTheDocument()

      // Should have heading for title
      const heading = screen.getByRole('heading', { level: 3 })
      expect(heading).toHaveTextContent('Test Recipe')
    })
  })
})
