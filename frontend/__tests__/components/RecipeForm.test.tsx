/**
 * Form validation and interaction tests for RecipeForm component
 *
 * Tests:
 * - Form rendering
 * - Input validation
 * - Form submission
 * - API interaction mocking
 * - User interactions
 */

import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { RecipeForm } from '@/components/RecipeForm'
import { api } from '@/lib/api'

// Mock the API module
jest.mock('@/lib/api', () => ({
  api: {
    getCategories: jest.fn(),
    createRecipe: jest.fn(),
    updateRecipe: jest.fn(),
  },
}))

// Mock useRouter from next/navigation (already mocked in jest.setup.js, but we need to access it)
const mockPush = jest.fn()
const mockBack = jest.fn()
jest.mock('next/navigation', () => ({
  useRouter: () => ({
    push: mockPush,
    back: mockBack,
  }),
}))

describe('RecipeForm Component', () => {
  const mockCategories = [
    { id: 1, name: 'Desserts', description: 'Sweet treats' },
    { id: 2, name: 'Main Course', description: 'Main dishes' },
    { id: 3, name: 'Appetizers', description: 'Starters' },
  ]

  beforeEach(() => {
    // Reset mocks before each test
    jest.clearAllMocks()
    ;(api.getCategories as jest.Mock).mockResolvedValue(mockCategories)
  })

  describe('Rendering', () => {
    it('renders all form fields', async () => {
      render(<RecipeForm />)

      // Wait for categories to load
      await waitFor(() => {
        expect(screen.getByLabelText(/recipe title/i)).toBeInTheDocument()
      })

      expect(screen.getByLabelText(/description/i)).toBeInTheDocument()
      expect(screen.getByLabelText(/prep time/i)).toBeInTheDocument()
      expect(screen.getByLabelText(/cook time/i)).toBeInTheDocument()
      expect(screen.getByLabelText(/servings/i)).toBeInTheDocument()
      expect(screen.getByPlaceholderText(/step 1/i)).toBeInTheDocument()
    })

    it('loads and displays categories', async () => {
      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByText('Desserts')).toBeInTheDocument()
      })

      expect(screen.getByText('Main Course')).toBeInTheDocument()
      expect(screen.getByText('Appetizers')).toBeInTheDocument()
      expect(api.getCategories).toHaveBeenCalledTimes(1)
    })

    it('renders with one ingredient input by default', () => {
      render(<RecipeForm />)

      const ingredientInputs = screen.getAllByPlaceholderText(/ingredient name/i)
      expect(ingredientInputs).toHaveLength(1)
    })

    it('shows Create Recipe button for new recipe', () => {
      render(<RecipeForm />)

      expect(screen.getByRole('button', { name: /create recipe/i })).toBeInTheDocument()
    })

    it('shows Update Recipe button for edit mode', () => {
      const mockRecipe = {
        id: 1,
        title: 'Test Recipe',
        description: 'Test description',
        instructions: 'Test instructions',
        prep_time: 10,
        cook_time: 20,
        servings: 4,
        categories: [],
        ingredients: [],
        created_at: '2024-01-01T00:00:00Z',
        updated_at: '2024-01-01T00:00:00Z',
      }

      render(<RecipeForm recipe={mockRecipe} isEdit={true} />)

      expect(screen.getByRole('button', { name: /update recipe/i })).toBeInTheDocument()
    })
  })

  describe('Form Validation', () => {
    it('requires recipe title', async () => {
      const user = userEvent.setup()
      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByLabelText(/recipe title/i)).toBeInTheDocument()
      })

      const titleInput = screen.getByLabelText(/recipe title/i)
      expect(titleInput).toBeRequired()
    })

    it('requires instructions', async () => {
      const user = userEvent.setup()
      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByPlaceholderText(/step 1/i)).toBeInTheDocument()
      })

      const instructionsInput = screen.getByPlaceholderText(/step 1/i)
      expect(instructionsInput).toBeRequired()
    })

    it('validates minimum prep time is 0', () => {
      render(<RecipeForm />)

      const prepTimeInput = screen.getByLabelText(/prep time/i)
      expect(prepTimeInput).toHaveAttribute('min', '0')
    })

    it('validates minimum servings is 1', () => {
      render(<RecipeForm />)

      const servingsInput = screen.getByLabelText(/servings/i)
      expect(servingsInput).toHaveAttribute('min', '1')
    })
  })

  describe('User Interactions', () => {
    it('allows typing in title field', async () => {
      const user = userEvent.setup()
      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByLabelText(/recipe title/i)).toBeInTheDocument()
      })

      const titleInput = screen.getByLabelText(/recipe title/i)
      await user.type(titleInput, 'My Test Recipe')

      expect(titleInput).toHaveValue('My Test Recipe')
    })

    it('allows typing in description field', async () => {
      const user = userEvent.setup()
      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByLabelText(/description/i)).toBeInTheDocument()
      })

      const descInput = screen.getByLabelText(/description/i)
      await user.type(descInput, 'A delicious recipe')

      expect(descInput).toHaveValue('A delicious recipe')
    })

    it('allows adding ingredients', async () => {
      const user = userEvent.setup()
      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByText(/add ingredient/i)).toBeInTheDocument()
      })

      const addButton = screen.getByRole('button', { name: /add ingredient/i })
      await user.click(addButton)

      const ingredientInputs = screen.getAllByPlaceholderText(/ingredient name/i)
      expect(ingredientInputs).toHaveLength(2)
    })

    it('allows removing ingredients', async () => {
      const user = userEvent.setup()
      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByText(/add ingredient/i)).toBeInTheDocument()
      })

      // Add a second ingredient
      const addButton = screen.getByRole('button', { name: /add ingredient/i })
      await user.click(addButton)

      // Find and click the remove button
      const removeButtons = screen.getAllByRole('button', { name: '' }).filter(
        btn => btn.querySelector('svg path[d*="M19 7l"]') // SVG trash icon
      )
      await user.click(removeButtons[0])

      const ingredientInputs = screen.getAllByPlaceholderText(/ingredient name/i)
      expect(ingredientInputs).toHaveLength(1)
    })

    it('allows toggling categories', async () => {
      const user = userEvent.setup()
      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByText('Desserts')).toBeInTheDocument()
      })

      const dessertsButton = screen.getByRole('button', { name: 'Desserts' })

      // Initially not selected
      expect(dessertsButton).toHaveClass('bg-gray-200')

      // Click to select
      await user.click(dessertsButton)
      expect(dessertsButton).toHaveClass('bg-indigo-600')

      // Click again to deselect
      await user.click(dessertsButton)
      expect(dessertsButton).toHaveClass('bg-gray-200')
    })
  })

  describe('Form Submission', () => {
    it('creates a new recipe on submit', async () => {
      const user = userEvent.setup()
      const mockNewRecipe = { id: 1, title: 'New Recipe' }
      ;(api.createRecipe as jest.Mock).mockResolvedValue(mockNewRecipe)

      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByLabelText(/recipe title/i)).toBeInTheDocument()
      })

      // Fill in required fields
      const titleInput = screen.getByLabelText(/recipe title/i)
      const instructionsInput = screen.getByPlaceholderText(/step 1/i)

      await user.type(titleInput, 'Test Recipe')
      await user.type(instructionsInput, 'Test instructions')

      // Submit form
      const submitButton = screen.getByRole('button', { name: /create recipe/i })
      await user.click(submitButton)

      await waitFor(() => {
        expect(api.createRecipe).toHaveBeenCalledWith(
          expect.objectContaining({
            title: 'Test Recipe',
            instructions: 'Test instructions',
          })
        )
      })

      expect(mockPush).toHaveBeenCalledWith('/recipes/1')
    })

    it('updates existing recipe on submit in edit mode', async () => {
      const user = userEvent.setup()
      const mockRecipe = {
        id: 1,
        title: 'Original Title',
        description: '',
        instructions: 'Original instructions',
        prep_time: null,
        cook_time: null,
        servings: null,
        categories: [],
        ingredients: [],
        created_at: '2024-01-01T00:00:00Z',
        updated_at: '2024-01-01T00:00:00Z',
      }
      ;(api.updateRecipe as jest.Mock).mockResolvedValue(mockRecipe)

      render(<RecipeForm recipe={mockRecipe} isEdit={true} />)

      await waitFor(() => {
        expect(screen.getByLabelText(/recipe title/i)).toBeInTheDocument()
      })

      // Update title
      const titleInput = screen.getByLabelText(/recipe title/i)
      await user.clear(titleInput)
      await user.type(titleInput, 'Updated Title')

      // Submit form
      const submitButton = screen.getByRole('button', { name: /update recipe/i })
      await user.click(submitButton)

      await waitFor(() => {
        expect(api.updateRecipe).toHaveBeenCalledWith(
          1,
          expect.objectContaining({
            title: 'Updated Title',
          })
        )
      })

      expect(mockPush).toHaveBeenCalledWith('/recipes/1')
    })

    it('displays error message on submission failure', async () => {
      const user = userEvent.setup()
      const errorMessage = 'Failed to create recipe'
      ;(api.createRecipe as jest.Mock).mockRejectedValue(new Error(errorMessage))

      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByLabelText(/recipe title/i)).toBeInTheDocument()
      })

      // Fill in required fields
      const titleInput = screen.getByLabelText(/recipe title/i)
      const instructionsInput = screen.getByPlaceholderText(/step 1/i)

      await user.type(titleInput, 'Test Recipe')
      await user.type(instructionsInput, 'Test instructions')

      // Submit form
      const submitButton = screen.getByRole('button', { name: /create recipe/i })
      await user.click(submitButton)

      await waitFor(() => {
        expect(screen.getByText(errorMessage)).toBeInTheDocument()
      })
    })

    it('shows loading state during submission', async () => {
      const user = userEvent.setup()
      ;(api.createRecipe as jest.Mock).mockImplementation(
        () => new Promise(resolve => setTimeout(resolve, 100))
      )

      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByLabelText(/recipe title/i)).toBeInTheDocument()
      })

      // Fill in required fields
      const titleInput = screen.getByLabelText(/recipe title/i)
      const instructionsInput = screen.getByPlaceholderText(/step 1/i)

      await user.type(titleInput, 'Test Recipe')
      await user.type(instructionsInput, 'Test instructions')

      // Submit form
      const submitButton = screen.getByRole('button', { name: /create recipe/i })
      await user.click(submitButton)

      // Should show loading text
      expect(screen.getByText(/creating.../i)).toBeInTheDocument()
    })

    it('calls router.back() when cancel button is clicked', async () => {
      const user = userEvent.setup()
      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByRole('button', { name: /cancel/i })).toBeInTheDocument()
      })

      const cancelButton = screen.getByRole('button', { name: /cancel/i })
      await user.click(cancelButton)

      expect(mockBack).toHaveBeenCalledTimes(1)
    })
  })

  describe('API Mocking', () => {
    it('handles API error when fetching categories', async () => {
      const consoleErrorSpy = jest.spyOn(console, 'error').mockImplementation()
      ;(api.getCategories as jest.Mock).mockRejectedValue(new Error('Network error'))

      render(<RecipeForm />)

      await waitFor(() => {
        expect(consoleErrorSpy).toHaveBeenCalledWith(
          'Failed to fetch categories:',
          expect.any(Error)
        )
      })

      consoleErrorSpy.mockRestore()
    })

    it('filters out empty ingredients before submission', async () => {
      const user = userEvent.setup()
      ;(api.createRecipe as jest.Mock).mockResolvedValue({ id: 1 })

      render(<RecipeForm />)

      await waitFor(() => {
        expect(screen.getByLabelText(/recipe title/i)).toBeInTheDocument()
      })

      // Fill in required fields
      await user.type(screen.getByLabelText(/recipe title/i), 'Test Recipe')
      await user.type(screen.getByPlaceholderText(/step 1/i), 'Test instructions')

      // Leave ingredient field empty
      const ingredientInput = screen.getByPlaceholderText(/ingredient name/i)
      expect(ingredientInput).toHaveValue('')

      // Submit form
      const submitButton = screen.getByRole('button', { name: /create recipe/i })
      await user.click(submitButton)

      await waitFor(() => {
        expect(api.createRecipe).toHaveBeenCalledWith(
          expect.objectContaining({
            ingredients: [], // Empty ingredients should be filtered out
          })
        )
      })
    })
  })
})
