import json
from abc import ABC, abstractmethod
from typing import List, Dict, Any
import os


# Definición del tipo de dato para una tarea
Task = Dict[str, Any]

class ITaskStorage(ABC):
    """
    Define la interfaz (Contrato) para cualquier mecanismo de almacenamiento de tareas.
    Cumple con el Principio de Segregación de Interfaces (ISP): pequeña y enfocada.
    """

    @abstractmethod
    def add_task(self, task: Task) -> None:
        pass

    @abstractmethod
    def get_all_tasks(self) -> List[Task]:
        pass

    @abstractmethod
    def update_task_status(self, task_id: int, completed: bool) -> bool:
        pass

class JsonTaskStorage(ITaskStorage):
    """
    Estrategia que implementa el almacenamiento persistente usando un archivo JSON.
    Cumple con el Principio de Sustitución de Liskov (LSP).
    """

    def __init__(self, filename: str = "tasks.json"):
        self.filename = filename
        self._initialize_file()

    def _initialize_file(self):
        """Asegura que el archivo JSON exista y contenga una lista válida."""
        if not os.path.exists(self.filename):
            self._write_all([])
            return

        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if not isinstance(data, list):
                    # Si el archivo existe pero el formato es incorrecto, lo reinicia
                    self._write_all([])
        except (json.JSONDecodeError, FileNotFoundError):
            # Si el archivo está vacío o corrupto, lo reinicia
            self._write_all([])

    def _read_all(self) -> List[Task]:
        """Lee y retorna todas las tareas del archivo."""
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _write_all(self, tasks: List[Task]):
        """Escribe la lista completa de tareas en el archivo."""
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(tasks, f, indent=4)

    def add_task(self, task: Task) -> None:
        tasks = self._read_all()
        # Generar un ID secuencial basado en las tareas existentes
        next_id = max([t['id'] for t in tasks if 'id' in t] + [0]) + 1
        
        task['id'] = next_id
        task['completed'] = False
        tasks.append(task)
        
        self._write_all(tasks)
        print(f"Tarea ID {next_id} ('{task['title']}') guardada persistentemente.")

    def get_all_tasks(self) -> List[Task]:
        return self._read_all()

    def update_task_status(self, task_id: int, completed: bool) -> bool:
        tasks = self._read_all()
        updated = False
        
        for task in tasks:
            if task.get('id') == task_id:
                task['completed'] = completed
                updated = True
                break
        
        if updated:
            self._write_all(tasks)
            print(f"Tarea ID {task_id} actualizada. Completada: {completed}")
        else:
            print(f"Error: Tarea con ID {task_id} no encontrada.")
            
        return updated



class TaskManager:
    """
    Clase de alto nivel que gestiona la lógica de negocio.
    Depende de la abstracción (ITaskStorage), cumpliendo con:
    1. Inversión de Dependencias (DIP).
    2. Inyección de Dependencias (DI: a través del constructor).
    3. Abierto/Cerrado (OCP): Es fácil cambiar el almacenamiento sin modificar esta clase.
    """

    def __init__(self, storage: ITaskStorage):
        # Inyección de Dependencias
        self.storage = storage 

    # Cumple con el Principio de Responsabilidad Única (SRP) - solo lógica de negocio
    def create_task(self, title: str, description: str):
        new_task = {'title': title, 'description': description}
        self.storage.add_task(new_task)

    def list_all_tasks(self):
        tasks = self.storage.get_all_tasks()
        print("\n=== LISTA DE TAREAS ACTUALES ===")
        if not tasks:
            print("No hay tareas registradas.")
            return

        for task in tasks:
            status = "COMPLETADA" if task.get('completed') else "PENDIENTE"
            task_id = task.get('id', 'N/A')
            title = task.get('title', 'Sin título')
            description = task.get('description', 'Sin descripción')
            print(f"[{status}] ID {task_id}: {title} | {description}")
        print("===============================\n")

    def mark_task_complete(self, task_id: int):
        self.storage.update_task_status(task_id, True)

    def mark_task_incomplete(self, task_id: int):
        self.storage.update_task_status(task_id, False)

if __name__ == "__main__":
    print("--- INICIO DE LA APLICACIÓN DE GESTIÓN DE TAREAS ---")
    
    # 1. Configuración e Inyección de Dependencias:
    # Creamos la estrategia de persistencia JSON.
    json_storage_instance = JsonTaskStorage(filename="persistencia_tareas.json")
    
    # Inyectamos la dependencia en el TaskManager.
    manager = TaskManager(storage=json_storage_instance) 

    print("\n--- PASO 1: Creando y listando tareas ---")
    manager.create_task("Revisar patrones de diseño", "Estudiar el patrón Strategy y DI.")
    manager.create_task("Comprar componentes", "Placa base y memoria RAM.")
    
    manager.list_all_tasks()
    
    print("--- PASO 2: Marcando una tarea como completa ---")
    # Asumimos que "Revisar patrones de diseño" es la tarea 1
    manager.mark_task_complete(1)
    
    manager.list_all_tasks()

    print("\n--- PASO 3: Demostración de Persistencia (Nueva Instancia) ---")
    
    # Simulamos una nueva ejecución del programa, creando una nueva instancia 
    # del TaskManager, que cargará los datos guardados en 'persistencia_tareas.json'.
    print("El programa se reinicia y se cargan los datos desde el disco...")
    
    new_json_storage = JsonTaskStorage(filename="persistencia_tareas.json")
    new_manager = TaskManager(storage=new_json_storage)
    
    # Verificamos que la tarea 1 siga marcada como completa
    new_manager.list_all_tasks()
    
    print("--- FIN DEL PROGRAMA ---")
    print("Se ha generado o actualizado el archivo 'persistencia_tareas.json' con los datos.")