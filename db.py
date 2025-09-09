# BST Variation

from __future__ import annotations
from typing import List
import json

verbose = False

# The class for a particular node in the tree.
class Node():
    def  __init__(self,
                  age        : int       = None,
                  rownumbers : List[int] = [],
                  leftchild  : Node      = None,
                  rightchild : Node      = None):
        self.age        = age
        self.rownumbers = rownumbers
        self.leftchild  = leftchild
        self.rightchild = rightchild

# The class for a database.
class DB():
    def __init__(self,
                 rows : List[List] = [],
                 root : Node       = None):
        self.rows = rows
        self.root = root

    # Dump the rows of the database.
    def dump_rows(self) -> str:
        return('\n'.join([f'{i},{l[0]},{l[1]}' for i,l in enumerate(self.rows)]))
    
    # Dump the index of the database.
    def dump_index(self) -> str:
        def _to_dict(node) -> dict:
            return {
                "age"        : node.age,
                "rownumbers" : node.rownumbers,
                "leftchild"  : (_to_dict(node.leftchild) if node.leftchild is not None else None),
                "rightchild" : (_to_dict(node.rightchild) if node.rightchild is not None else None)
            }
        if self.root == None:
            dict_repr = {}
        else:
            dict_repr = _to_dict(self.root)
        return json.dumps(dict_repr,indent = 2)


    # Insert a row into the database and into the index.
    def insert(self,name: str, age: int):
        # First insert the row into the database.
        self.rows.append([name,age])
        # Now insert the row into the index.
        # If the index is empty, create a new node.
        if self.root == None:
            self.root = Node(age, [len(self.rows)-1])
            return
        # O/w, find the appropriate node and insert the row number.
        curr = self.root
        found = False
        while not found:
            if age == curr.age:
                curr.rownumbers.append(len(self.rows)-1)
                found = True
            elif age < curr.age:
                if curr.leftchild == None:
                    curr.leftchild = Node(age, [len(self.rows)-1])
                    found = True
                else:
                    curr = curr.leftchild
            else:
                if curr.rightchild == None:
                    curr.rightchild = Node(age, [len(self.rows)-1])
                    found = True
                else:
                    curr = curr.rightchild

    # Delete a row from the database and from the index.
    # For the index since it's a BST use the inorder successor when a replacement is needed.
    def delete(self,name:str):
        # First find the row in the database.
        row_num = -1
        for i in range(len(self.rows)):
            if self.rows[i][0] == name:
                row_num = i
                break
        if row_num == -1:
            return
        # Now delete the row from the index.
        # Find the appropriate node and delete the row number.
        curr = self.root
        parent = None
        found = False
        while not found:
            if self.rows[row_num][1] == curr.age:
                curr.rownumbers.remove(row_num)
                found = True
                # If the node has no row numbers, delete it
                if len(curr.rownumbers) == 0:
                    self.delete_node(curr,parent)
            elif self.rows[row_num][1] < curr.age:
                parent = curr
                curr = curr.leftchild
            else:
                parent = curr
                curr = curr.rightchild
        # Update the row numbers in the index
        self.update_rownumbers(self.root, row_num)
        # Delete the row from the database.
        del self.rows[row_num]

    def update_rownumbers(self, curr:Node, row_num:int):
        if curr == None:
            return
        for i in curr.rownumbers:
            if i > row_num:
                curr.rownumbers[curr.rownumbers.index(i)] -= 1
        self.update_rownumbers(curr.leftchild,row_num)
        self.update_rownumbers(curr.rightchild,row_num)

    def delete_node(self,curr:Node,parent:Node):
        # If the node is a leaf, simply chop it off
        if curr.leftchild == None and curr.rightchild == None:
            if parent == None:
                self.root = None
            elif parent.leftchild == curr:
                parent.leftchild = None
            else:
                parent.rightchild = None
        # If the node has just one child, remove the node and promote the child
        elif curr.leftchild == None:
            if parent == None:
                self.root = curr.rightchild
            elif parent.leftchild == curr:
                parent.leftchild = curr.rightchild
            else:
                parent.rightchild = curr.rightchild
        elif curr.rightchild == None:
            if parent == None:
                self.root = curr.leftchild
            elif parent.leftchild == curr:
                parent.leftchild = curr.leftchild
            else:
                parent.rightchild = curr.leftchild
        # If the node has two children, find the IOS to replace it
        else:
            ios = curr.rightchild
            ios_parent = curr
            while ios.leftchild != None:
                ios_parent = ios
                ios = ios.leftchild
            # Copy IOS to curr
            curr.age = ios.age
            curr.rownumbers = ios.rownumbers
            # Delete IOS
            self.delete_node(ios,ios_parent)

    # Use the index to find a list of people whose age is specified.
    # This should return a list of the form:
    # [d,n1,n2,...]
    # Where d is the depth of the appropriate node in the index (BST)
    # and n1,n2,... are the people.
    def find_people(self,age:int):
        d = 0
        l = []
        curr = self.root
        found = False
        while not found:
            if age == curr.age:
                for i in curr.rownumbers:
                    l.append(self.rows[i][0])
                found = True
            elif age < curr.age:
                if curr.leftchild == None:
                    found = True
                else:
                    d += 1
                    curr = curr.leftchild
            else:
                if curr.rightchild == None:
                    found = True
                else:
                    d += 1
                    curr = curr.rightchild
        return [d] + l