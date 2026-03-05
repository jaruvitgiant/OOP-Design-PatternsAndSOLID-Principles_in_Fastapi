# FastAPI Task Management Application

แอปพลิเคชัน Task Management ที่สร้างด้วย FastAPI พร้อมสถาปัตยกรรมแบบ Clean ที่นำเสนอ Design Patterns และ SOLID Principles

---

## สรุป Design Patterns และ SOLID Principles ในโปรเจกต์

โปรเจกต์นี้นำเสนอสถาปัตยกรรมที่สะอาดและยืดหยุ่นมาก ต่อไปนี้คือรูปแบบและหลักการที่ใช้:

---

## Design Patterns ที่ใช้

### 1. Repository Pattern 🏗️

```
ประเภท: ITaskRepository (Interface)
  ├─ InMemoryTaskRepository (In-Memory)
  └─ SqlTaskRepository (SQLite)
```

**คำอธิบาย**: หนึ่งในรูปแบบที่สำคัญที่สุดใน clean architecture

- **วัตถุประสงค์**: ลดความสัมพันธ์ระหว่าง Business Logic กับ Database
- **ประโยชน์**: สามารถเปลี่ยนแปลงวิธีเก็บข้อมูลโดยไม่ต้องแก้ Service Code
- **ตัวอย่าง**: เปลี่ยนจาก In-Memory → SQLite โดยไม่ต้องสัมผัส `TaskService`

**Implementation**:
```python
class ITaskRepository(ABC):
    @abstractmethod
    def get_all(self) -> List[Task]:
        pass
    
    @abstractmethod
    def create(self, task: TaskCreate) -> Task:
        pass
    
    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[Task]:
        pass
```

---

### 2. Dependency Injection Pattern 💉

```python
def get_task_service(db: Session = Depends(get_db)):
    repo = SqlTaskRepository(db)
    return TaskService(repo)
```

**คำอธิบาย**: Dependencies ถูกส่งเข้า (inject) มากกว่าสร้างภายในคลาส

- **ประโยชน์**: 
  - ง่ายต่อการ test และ swap implementations
  - ทำให้ code loosely coupled
  - เพิ่มความยืดหยุ่นในการจัดการ dependencies
- **ใน FastAPI**: ใช้ `Depends()` เพื่อจัดการ dependency injection โดยอัตโนมัติ

---

### 3. Strategy Pattern 🎯

**คำอธิบาย**: `InMemoryTaskRepository` และ `SqlTaskRepository` คืออัลกอริทึมที่แตกต่างกัน (strategies) สำหรับเก็บข้อมูล

- `TaskService` ไม่รู้ว่าใช้ strategy ไหน เพียงแต่เรียกใช้ interface ที่กำหนด
- สามารถเพิ่ม strategy ใหม่ได้โดยสร้าง class ใหม่ที่ implement `ITaskRepository`

**ตัวอย่างการขยายด้วย Strategy ใหม่**:
```python
class MongoDbTaskRepository(ITaskRepository):
    # Implementation สำหรับ MongoDB
    pass

class FirebaseTaskRepository(ITaskRepository):
    # Implementation สำหรับ Firebase
    pass
```

---

### 4. Factory Pattern 🏭

```python
def get_task_service(db: Session = Depends(get_db)):  # ← Factory Function
    repo = SqlTaskRepository(db)
    return TaskService(repo)
```

**คำอธิบาย**: สร้าง object instances พร้อม dependencies ที่ถูกต้อง

- ลดความซับซ้อนของการสร้าง instances
- จัดเก็บ logic สำหรับการเลือก Repository implementation เพียงที่เดียว

---

## SOLID Principles ที่นำไปใช้

### S - Single Responsibility Principle ✅

**คำนิยาม**: แต่ละ class ควรมีความรับผิดชอบเพียงอย่างเดียว

```
TaskService     → ความรับผิดชอบ: Business Logic เท่านั้น
ITaskRepository → ความรับผิดชอบ: Data Access เท่านั้น
models.py       → ความรับผิดชอบ: Data Contracts เท่านั้น
database.py     → ความรับผิดชอบ: DB Connection เท่านั้น
main.py         → ความรับผิดชอบ: Route Definitions เท่านั้น
```

**ตัวอย่าง**: `TaskService` ไม่รู้จัก SQLAlchemy เลย มันแค่เรียก `repo.get_all()`

```python
class TaskService:
    def __init__(self, repo: ITaskRepository):
        self.repo = repo
    
    def get_tasks(self):
        return self.repo.get_all()  # ← ไม่มี SQL queries
    
    def create_task(self, task_in: TaskCreate):
        return self.repo.create(task_in)  # ← ไม่มี validate logic ที่ซับซ้อน
```

---

### O - Open/Closed Principle 📖

**คำนิยาม**: Class ควรเปิดให้ขยายได้ แต่ปิดให้แก้ไขไม่ได้

```
ปิด (Closed) : TaskService code ไม่ต้องเปลี่ยนแปลง
เปิด (Open)  : สามารถเพิ่ม Repository ใหม่ได้เสมอ
```

**ตัวอย่างการขยาย - เปิดสำหรับขยาย**:
```python
class PostgresTaskRepository(ITaskRepository):
    # ขยาย functionality ด้วย Repository ใหม่
    # โดยไม่แก้ TaskService เลย
    pass
```

**ปิดสำหรับการแก้ไข**:
- `TaskService` ไม่ต้องเปิดใจไปแก้ไข
- `ITaskRepository` interface ไม่ต้องเปลี่ยน

---

### L - Liskov Substitution Principle 🔄

**คำนิยาม**: Object ของ subclass ต้องสามารถแทนที่ object ของ parent class ได้

```python
# ทั้ง 2 repositories สามารถใช้แทนกันได้อย่างสมบูรณ์
repo1: ITaskRepository = InMemoryTaskRepository()
repo2: ITaskRepository = SqlTaskRepository(db)

# TaskService ไม่รู้ความแตกต่าง
service1 = TaskService(repo1)
service2 = TaskService(repo2)

# ผลลัพธ์เดียวกัน แม้ว่ามี implementation ต่างกัน
tasks1 = service1.get_tasks()
tasks2 = service2.get_tasks()
```

**ประโยชน์**:
- สามารถเปลี่ยนปลั๊กจาก In-Memory เป็น SQLite ได้ตามต้องการ
- ไม่มี side effects ที่ไม่คาดคิด
- Code ที่เขียนจะ robust และ flexible

---

### I - Interface Segregation Principle ✂️

**คำนิยาม**: Client ไม่ควรบังคับให้ depend บน interfaces ที่ไม่ใช้จริง

```python
class ITaskRepository(ABC):
    @abstractmethod
    def get_all(self) -> List[Task]:
        pass
    
    @abstractmethod
    def create(self, task: TaskCreate) -> Task:
        pass
    
    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[Task]:
        pass
```

**เหตุผล**: 
- Interface มี methods ที่จำเป็นเท่านั้น
- ไม่ "อ้วน" ไม่นำเสนอ methods ที่ไม่ใช้
- ทำให้ implementers ไม่ต้องสร้าง empty methods

**ตรงข้าม - Bad Design**:
```python
# ❌ ไม่ดี - เพราะ client อาจไม่ต้องใช้ทุก method
class IBadRepository(ABC):
    def get_all(self): pass
    def get_by_id(self): pass
    def create(self): pass
    def update(self): pass
    def delete(self): pass
    def bulk_insert(self): pass
    def export_to_csv(self): pass
```

---

### D - Dependency Inversion Principle 🔀

**คำนิยาม**: High-level modules ไม่ควร depend บน low-level modules ทั้งคู่ควร depend บน abstractions

```
❌ ไม่ดี (Tight Coupling):
    TaskService
        ↓
        └─→ SqlTaskRepository (Direct dependency)

✅ ดี (Loose Coupling):
    TaskService
        ↓
        └─→ ITaskRepository ← SqlTaskRepository
             (Abstraction)
                ↑
                └─ InMemoryTaskRepository
```

**ตัวอย่างการประยุกต์**:

```python
# High-level module (TaskService)
class TaskService:
    def __init__(self, repo: ITaskRepository):  # ← Depends on abstraction, not implementation
        self.repo = repo

# Low-level modules
class SqlTaskRepository(ITaskRepository):
    pass

class InMemoryTaskRepository(ITaskRepository):
    pass

# Dependency inversion: ทั้งสองต่างหมาย depend on ITaskRepository
```

**ประโยชน์**:
- ลดการ coupling ระหว่าง modules
- ง่ายต่อการทำ unit testing
- มีความยืดหยุ่นในการเปลี่ยน implementations

---

## Architecture Overview 🏗️

```
┌─────────────────────────────────────────────┐
│         FastAPI Routes (main.py)            │
│  @app.get("/tasks"), @app.post("/tasks")    │
└────────────────────┬────────────────────────┘
                     │ Depends(get_task_service)
                     ↓
┌─────────────────────────────────────────────┐
│          TaskService (Business Logic)       │
│  get_tasks(), create_task()                 │
└───────────────────┬────────────────────────┘
                    │ Depends on
                    ↓
┌─────────────────────────────────────────────┐
│      ITaskRepository (Abstract Interface)   │
└──────┬──────────────────────────┬──────────┘
       │                          │
   ┌───▼────────┐          ┌─────▼─────────┐
   │  In-Memory │          │   SQLite      │
   │ Repo       │          │ Repository    │
   └────────────┘          └───────────────┘
                                  │
                                  ↓
                          ┌──────────────┐
                          │  SQLAlchemy  │
                          │   + SQLite   │
                          └──────────────┘
```

---

## สรุปประโยชน์ของการออกแบบนี้ 🎁

| ประเด็น | ประโยชน์ |
|--------|---------|
| **ความยืดหยุ่น** | เปลี่ยน Database จาก In-Memory → SQLite ได้ง่าย โดยไม่แก้ Service Code |
| **Testability** | สามารถ mock repository ได้ง่าย สำหรับ unit test |
| **Maintainability** | แต่ละส่วนมี responsibility เดียว ง่ายต่อการดูแล |
| **Scalability** | เพิ่ม features ใหม่โดยสร้าง classes ใหม่ ไม่ต้องแก้ existing code |
| **Reusability** | `TaskService` สามารถใช้กับ repository ใด ๆ |
| **Code Quality** | ปฏิบัติตาม SOLID principles ทำให้ code professional |

---

## Project Structure

```
fastapi_app_Ta/
├── app/
│   ├── main.py           # FastAPI routes & startup
│   ├── models.py         # Pydantic models (DTOs)
│   ├── models_orm.py     # SQLAlchemy models
│   ├── repositories.py   # Data access layer
│   ├── services.py       # Business logic layer
│   ├── database.py       # Database configuration
│   └── __pycache__/
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

## Dependencies

- **FastAPI**: Web framework
- **SQLAlchemy**: ORM for database operations
- **Pydantic**: Data validation
- **Uvicorn**: ASGI server

---

## Installation & Running

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn app.main:app --reload

# Access the API
# http://localhost:8000/docs
```

---

## API Endpoints

### GET /tasks
ดึงข้อมูล tasks ทั้งหมด

### POST /tasks
สร้าง task ใหม่

```json
{
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "completed": false
}
```

---

## Key Takeaway 💡

โปรเจกต์นี้แสดงให้เห็นว่าการออกแบบแบบ Clean Architecture พร้อม Design Patterns และ SOLID Principles นั้น:

1. ทำให้ code ยืดหยุ่นและขยายได้ง่าย
2. ลดการ coupling ระหว่าง components
3. เพิ่ม testability และ maintainability
4. เป็นแบบอย่างที่ดีสำหรับโปรเจกต์ขนาดใหญ่
5. ความตั้งใจในการออกแบบจะเห็นได้ชัดตั้งแต่เริ่มต้น
