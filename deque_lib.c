#include <stdio.h>
#include <stdlib.h>

typedef struct Node {
    int value;
    struct Node* prev;
    struct Node* next;
} Node;

typedef struct Deque {
    Node* head;
    Node* tail;
    int size;
} Deque;

__declspec(dllexport) Deque* createDeque() {
    Deque* dq = (Deque*)malloc(sizeof(Deque));
    dq->head = dq->tail = NULL;
    dq->size = 0;
    return dq;
}

__declspec(dllexport) void destroyDeque(Deque* dq) {
    Node* cur = dq->head;
    while (cur) {
        Node* tmp = cur;
        cur = cur->next;
        free(tmp);
    }
    free(dq);
}

__declspec(dllexport) void pushFront(Deque* dq, int value) {
    Node* node = (Node*)malloc(sizeof(Node));
    node->value = value;
    node->prev = NULL;
    node->next = dq->head;
    if (dq->head) dq->head->prev = node;
    else dq->tail = node;
    dq->head = node;
    dq->size++;
}

__declspec(dllexport) void pushBack(Deque* dq, int value) {
    Node* node = (Node*)malloc(sizeof(Node));
    node->value = value;
    node->next = NULL;
    node->prev = dq->tail;
    if (dq->tail) dq->tail->next = node;
    else dq->head = node;
    dq->tail = node;
    dq->size++;
}

__declspec(dllexport) int popFront(Deque* dq, int* out) {
    if (dq->size == 0) return 0;
    Node* node = dq->head;
    *out = node->value;
    dq->head = node->next;
    if (dq->head) dq->head->prev = NULL;
    else dq->tail = NULL;
    free(node);
    dq->size--;
    return 1;
}

__declspec(dllexport) int popBack(Deque* dq, int* out) {
    if (dq->size == 0) return 0;
    Node* node = dq->tail;
    *out = node->value;
    dq->tail = node->prev;
    if (dq->tail) dq->tail->next = NULL;
    else dq->head = NULL;
    free(node);
    dq->size--;
    return 1;
}

__declspec(dllexport) int getSize(Deque* dq) {
    return dq->size;
}

__declspec(dllexport) int getElement(Deque* dq, int index, int* out) {
    if (index < 0 || index >= dq->size) return 0;
    Node* cur = dq->head;
    for (int i = 0; i < index; i++) cur = cur->next;
    *out = cur->value;
    return 1;
}

__declspec(dllexport) void clearDeque(Deque* dq) {
    Node* cur = dq->head;
    while (cur) {
        Node* tmp = cur;
        cur = cur->next;
        free(tmp);
    }
    dq->head = dq->tail = NULL;
    dq->size = 0;
}

__declspec(dllexport) void moveExtreme(Deque* dq, int findMax, int position) {
    if (dq->size == 0) return;
    
    Node* cur = dq->head;
    Node* best = cur;
    while (cur) {
        if ((findMax && cur->value > best->value) ||
            (!findMax && cur->value < best->value))
            best = cur;
        cur = cur->next;
    }
    
    int value = best->value;
    
    if (best->prev) best->prev->next = best->next;
    else dq->head = best->next;
    if (best->next) best->next->prev = best->prev;
    else dq->tail = best->prev;
    free(best);
    dq->size--;
    
    if (position == 0) pushFront(dq, value);
    else if (position == 2) pushBack(dq, value);
    else {
        if (dq->size == 0) { pushFront(dq, value); return; }
        int mid = dq->size / 2;
        Node* c = dq->head;
        for (int i = 0; i < mid; i++) c = c->next;
        Node* node = (Node*)malloc(sizeof(Node));
        node->value = value;
        node->prev = c->prev;
        node->next = c;
        if (c->prev) c->prev->next = node;
        else dq->head = node;
        c->prev = node;
        dq->size++;
    }
}