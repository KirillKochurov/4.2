class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None

class DequePython:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
    
    def push_front(self, value):
        node = Node(value)
        node.next = self.head
        if self.head:
            self.head.prev = node
        else:
            self.tail = node
        self.head = node
        self.size += 1
    
    def push_back(self, value):
        node = Node(value)
        node.prev = self.tail
        if self.tail:
            self.tail.next = node
        else:
            self.head = node
        self.tail = node
        self.size += 1
    
    def pop_front(self):
        if self.size == 0:
            return None
        node = self.head
        value = node.value
        self.head = node.next
        if self.head:
            self.head.prev = None
        else:
            self.tail = None
        self.size -= 1
        return value
    
    def pop_back(self):
        if self.size == 0:
            return None
        node = self.tail
        value = node.value
        self.tail = node.prev
        if self.tail:
            self.tail.next = None
        else:
            self.head = None
        self.size -= 1
        return value
    
    def get_size(self):
        return self.size
    
    def get_element(self, index):
        if index < 0 or index >= self.size:
            return None
        current = self.head
        for _ in range(index):
            current = current.next
        return current.value
    
    def get_all_elements(self):
        elements = []
        current = self.head
        while current:
            elements.append(current.value)
            current = current.next
        return elements
    
    def clear(self):
        self.head = None
        self.tail = None
        self.size = 0
    
    def move_extreme(self, find_max, position):
        if self.size == 0:
            return
        current = self.head
        extreme_node = current
        while current:
            if find_max and current.value > extreme_node.value:
                extreme_node = current
            elif not find_max and current.value < extreme_node.value:
                extreme_node = current
            current = current.next
        value = extreme_node.value
        if extreme_node.prev:
            extreme_node.prev.next = extreme_node.next
        else:
            self.head = extreme_node.next
        if extreme_node.next:
            extreme_node.next.prev = extreme_node.prev
        else:
            self.tail = extreme_node.prev
        self.size -= 1
        if position == 0:
            self.push_front(value)
        elif position == 2:
            self.push_back(value)
        else:
            self._insert_at_middle(value)
    
    def _insert_at_middle(self, value):
        if self.size == 0:
            self.push_front(value)
            return
        mid = self.size // 2
        current = self.head
        for _ in range(mid):
            current = current.next
        node = Node(value)
        node.prev = current.prev
        node.next = current
        if current.prev:
            current.prev.next = node
        else:
            self.head = node
        current.prev = node
        self.size += 1