# Chapter 5: Object-Oriented Programming

## Key Concepts

**Encapsulation** is the bundling of data and methods that operate on that data within a single unit (class).

**Inheritance** allows a class to inherit properties and methods from another class, promoting code reuse.

**Polymorphism** means the ability of different objects to respond to the same message in different ways.

## Important Principles

- Abstraction involves hiding complex implementation details and showing only necessary features
- Classes serve as blueprints for creating objects
- Objects are instances of classes that contain both data and behavior

## Design Patterns

**The Singleton pattern** ensures a class has only one instance and provides a global point of access to it.

**Factory pattern** is a creational pattern that provides an interface for creating objects without specifying their exact classes.

## SOLID Principles

- **Single Responsibility Principle** states that a class should have only one reason to change
- **Open-Closed Principle** means classes should be open for extension but closed for modification
- **Liskov Substitution Principle** requires that objects of a superclass should be replaceable with objects of a subclass

## Access Modifiers

**Public members** are accessible from anywhere in the program.

**Private members** are accessible only within the class they are declared in.

**Protected members** are accessible within the class and its subclasses.

## Examples

Here's an example of a simple class in Python:

```python
class Dog:
    def __init__(self, name):
        self.name = name

    def bark(self):
        return f"{self.name} says woof!"
```

This example demonstrates basic class structure but wouldn't make a good flashcard.
