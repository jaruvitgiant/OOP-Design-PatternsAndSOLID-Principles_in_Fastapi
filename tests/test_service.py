"""
Unit tests for TaskService

Demonstrates the benefit of Dependency Injection and SOLID principles:
- TaskService is isolated from actual repository implementations
- Tests use Mock objects instead of real database
- Easy to test business logic without external dependencies
"""

from unittest.mock import Mock, MagicMock, patch
import pytest

from app.services import TaskService
from app.models import Task, TaskCreate
from app.repositories import ITaskRepository


class TestTaskService:
    """Test suite for TaskService"""

    @pytest.fixture
    def mock_repository(self):
        """Create a mock repository for testing"""
        return Mock(spec=ITaskRepository)

    @pytest.fixture
    def task_service(self, mock_repository):
        """Create a TaskService instance with mock repository"""
        return TaskService(mock_repository)

    @pytest.fixture
    def sample_task(self):
        """Create a sample task for testing"""
        return Task(
            id=1,
            title="Test Task",
            description="Test Description",
            completed=False
        )

    @pytest.fixture
    def sample_task_create(self):
        """Create sample task input for testing"""
        return TaskCreate(
            title="New Task",
            description="New Description",
            completed=False
        )

    # =====================
    # Tests for get_tasks()
    # =====================

    def test_get_tasks_returns_all_tasks(self, task_service, mock_repository, sample_task):
        """
        GIVEN: Mock repository that returns a list of tasks
        WHEN: get_tasks() is called
        THEN: Should return the list from repository
        """
        # Arrange
        expected_tasks = [sample_task]
        mock_repository.get_all.return_value = expected_tasks

        # Act
        result = task_service.get_tasks()

        # Assert
        assert result == expected_tasks
        mock_repository.get_all.assert_called_once()

    def test_get_tasks_returns_empty_list(self, task_service, mock_repository):
        """
        GIVEN: Mock repository that returns an empty list
        WHEN: get_tasks() is called
        THEN: Should return empty list
        """
        # Arrange
        mock_repository.get_all.return_value = []

        # Act
        result = task_service.get_tasks()

        # Assert
        assert result == []
        assert len(result) == 0

    def test_get_tasks_calls_repository_once(self, task_service, mock_repository):
        """
        GIVEN: TaskService with mock repository
        WHEN: get_tasks() is called multiple times
        THEN: Repository should be called the same number of times
        """
        # Arrange
        mock_repository.get_all.return_value = []

        # Act
        task_service.get_tasks()
        task_service.get_tasks()
        task_service.get_tasks()

        # Assert
        assert mock_repository.get_all.call_count == 3

    # =====================
    # Tests for create_task()
    # =====================

    def test_create_task_success(self, task_service, mock_repository, sample_task_create, sample_task):
        """
        GIVEN: Valid TaskCreate input
        WHEN: create_task() is called
        THEN: Should call repository.create() and return the created task
        """
        # Arrange
        mock_repository.create.return_value = sample_task

        # Act
        result = task_service.create_task(sample_task_create)

        # Assert
        assert result == sample_task
        assert result.id == 1
        assert result.title == "Test Task"
        mock_repository.create.assert_called_once_with(sample_task_create)

    def test_create_task_with_description(self, task_service, mock_repository, sample_task):
        """
        GIVEN: TaskCreate with description
        WHEN: create_task() is called
        THEN: Should pass the complete data to repository
        """
        # Arrange
        task_input = TaskCreate(
            title="Task with Description",
            description="Detailed description",
            completed=False
        )
        mock_repository.create.return_value = sample_task

        # Act
        result = task_service.create_task(task_input)

        # Assert
        mock_repository.create.assert_called_once_with(task_input)
        assert result.title == "Test Task"

    def test_create_task_without_description(self, task_service, mock_repository):
        """
        GIVEN: TaskCreate without optional description
        WHEN: create_task() is called
        THEN: Should handle optional field gracefully
        """
        # Arrange
        task_input = TaskCreate(
            title="Simple Task",
            completed=False
        )
        expected_task = Task(
            id=1,
            title="Simple Task",
            description=None,
            completed=False
        )
        mock_repository.create.return_value = expected_task

        # Act
        result = task_service.create_task(task_input)

        # Assert
        assert result.description is None
        mock_repository.create.assert_called_once()

    def test_create_task_sets_completed_status(self, task_service, mock_repository):
        """
        GIVEN: TaskCreate with specific completed status
        WHEN: create_task() is called
        THEN: Should preserve the completed status
        """
        # Arrange
        task_input = TaskCreate(
            title="Completed Task",
            completed=True
        )
        expected_task = Task(
            id=1,
            title="Completed Task",
            description=None,
            completed=True
        )
        mock_repository.create.return_value = expected_task

        # Act
        result = task_service.create_task(task_input)

        # Assert
        assert result.completed is True

    # =====================
    # Tests for Dependency Injection
    # =====================

    def test_service_works_with_different_repositories(self, sample_task_create, sample_task):
        """
        GIVEN: TaskService initialized with different mock repositories
        WHEN: Same operation is called
        THEN: Should work seamlessly with any ITaskRepository implementation
        
        This test demonstrates the LISKOV SUBSTITUTION PRINCIPLE
        """
        # Arrange
        repo1 = Mock(spec=ITaskRepository)
        repo2 = Mock(spec=ITaskRepository)

        repo1.create.return_value = sample_task
        repo2.create.return_value = sample_task

        service1 = TaskService(repo1)
        service2 = TaskService(repo2)

        # Act
        result1 = service1.create_task(sample_task_create)
        result2 = service2.create_task(sample_task_create)

        # Assert
        assert result1 == result2
        assert repo1.create.called
        assert repo2.create.called

    # =====================
    # Tests for Error Handling
    # =====================

    def test_create_task_repository_error(self, task_service, mock_repository, sample_task_create):
        """
        GIVEN: Repository raises an exception
        WHEN: create_task() is called
        THEN: Exception should propagate
        """
        # Arrange
        mock_repository.create.side_effect = Exception("Database error")

        # Act & Assert
        with pytest.raises(Exception, match="Database error"):
            task_service.create_task(sample_task_create)

    def test_get_tasks_repository_error(self, task_service, mock_repository):
        """
        GIVEN: Repository.get_all() raises an exception
        WHEN: get_tasks() is called
        THEN: Exception should propagate
        """
        # Arrange
        mock_repository.get_all.side_effect = Exception("Database connection error")

        # Act & Assert
        with pytest.raises(Exception, match="Database connection error"):
            task_service.get_tasks()

    # =====================
    # Integration-like Tests
    # =====================

    def test_workflow_create_and_get_task(self, task_service, mock_repository, sample_task_create, sample_task):
        """
        GIVEN: Empty repository
        WHEN: Task is created then retrieved
        THEN: Should have the created task in the list
        
        This simulates a basic workflow
        """
        # Arrange
        mock_repository.create.return_value = sample_task
        mock_repository.get_all.return_value = [sample_task]

        # Act
        created = task_service.create_task(sample_task_create)
        all_tasks = task_service.get_tasks()

        # Assert
        assert created.id == 1
        assert len(all_tasks) == 1
        assert all_tasks[0].id == created.id

    def test_service_independent_from_repository_implementation(self):
        """
        GIVEN: TaskService expects ITaskRepository interface
        WHEN: Any class implementing ITaskRepository is used
        THEN: TaskService should work regardless of implementation details
        
        This demonstrates the DEPENDENCY INVERSION PRINCIPLE
        """
        # Custom mock repository
        custom_repo = Mock(spec=ITaskRepository)
        custom_repo.get_all.return_value = [
            Task(id=1, title="Task 1", description="Desc 1", completed=False)
        ]

        # TaskService doesn't care about the actual implementation
        service = TaskService(custom_repo)
        tasks = service.get_tasks()

        # Assert
        assert len(tasks) == 1
        assert tasks[0].title == "Task 1"


# =====================
# Parametrized Tests
# =====================

@pytest.mark.parametrize("task_title,expected_created", [
    ("Buy groceries", True),
    ("Write documentation", True),
    ("Refactor code", True),
])
def test_create_task_with_various_inputs(task_title, expected_created):
    """
    GIVEN: Various task titles
    WHEN: create_task() is called with each title
    THEN: Should successfully create a task
    """
    # Arrange
    mock_repo = Mock(spec=ITaskRepository)
    service = TaskService(mock_repo)
    task_input = TaskCreate(title=task_title, completed=False)
    mock_repo.create.return_value = Task(
        id=1,
        title=task_title,
        description=None,
        completed=False
    )

    # Act
    result = service.create_task(task_input)

    # Assert
    assert expected_created
    assert result.title == task_title


# =====================
# Test Markers
# =====================

@pytest.mark.unit
def test_marked_as_unit_test():
    """
    Example test with pytest marker
    
    Run with: pytest -m unit
    """
    mock_repo = Mock(spec=ITaskRepository)
    service = TaskService(mock_repo)
    mock_repo.get_all.return_value = []

    assert service.get_tasks() == []
