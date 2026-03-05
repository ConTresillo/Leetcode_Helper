**Lecture: Queues**

**Introduction**

In computer science and mathematics, a queue is a fundamental data structure that follows the First-In-First-Out (FIFO) principle. It is a linear data structure that allows elements to be added and removed in a specific order. In this lecture, we will explore the concept of queues, their types, operations, and applications.

**Definition of a Queue**

A queue is a collection of elements that are ordered in a sequence, where each element is added to the end of the queue and removed from the front of the queue. The first element added to the queue is the first one to be removed, and this is known as the FIFO principle.

**Types of Queues**

There are two main types of queues:

1. **Single-Ended Queue**: This type of queue allows elements to be added and removed from only one end, which is the front of the queue.
2. **Double-Ended Queue**: This type of queue allows elements to be added and removed from both ends, the front and the rear of the queue.

**Operations on a Queue**

The following operations can be performed on a queue:

1. **Enqueue**: Adding an element to the end of the queue.
2. **Dequeue**: Removing an element from the front of the queue.
3. **Peek**: Viewing the element at the front of the queue without removing it.
4. **IsEmpty**: Checking if the queue is empty.
5. **Size**: Getting the number of elements in the queue.

**Queue Operations Example**

Suppose we have a queue of integers: `[1, 2, 3, 4, 5]`. We can perform the following operations:

- Enqueue(6): `[1, 2, 3, 4, 5, 6]`
- Dequeue(): `[2, 3, 4, 5, 6]`
- Peek(): `1` (the element at the front of the queue)
- IsEmpty(): `False` (the queue is not empty)
- Size(): `5` (the number of elements in the queue)

**Applications of Queues**

Queues have numerous applications in computer science and real-world scenarios:

1. **Job Scheduling**: Queues are used to schedule jobs in a computer system, where each job is added to the queue and executed in the order it was received.
2. **Network Protocols**: Queues are used in network protocols to manage data packets and ensure that they are delivered in the correct order.
3. **Banking Systems**: Queues are used in banking systems to manage customer transactions and ensure that they are processed in the correct order.

**Conclusion**

In conclusion, queues are a fundamental data structure that follows the FIFO principle. They have two main types: single-ended and double-ended queues. Queues support various operations, including enqueue, dequeue, peek, is-empty, and size. Queues have numerous applications in computer science and real-world scenarios, including job scheduling, network protocols, and banking systems.