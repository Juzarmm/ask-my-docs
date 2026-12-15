# SQL Basics

SQL is the language for working with relational databases. Data lives in tables, and each table has rows and named columns. A database stays consistent because it enforces rules such as types and unique keys.

## Queries

`SELECT` reads data. `SELECT name, email FROM users WHERE active = true ORDER BY name LIMIT 10` returns active users sorted by name. `WHERE` filters rows, `ORDER BY` sorts them, and `LIMIT` caps the number of rows.

`INSERT` adds rows, `UPDATE` changes existing rows, and `DELETE` removes rows. Always use a `WHERE` clause with `UPDATE` and `DELETE` unless you really mean to change the whole table.

## Keys, joins, and indexes

A primary key is a column that uniquely identifies each row, such as `id`. A foreign key is a column that points to the primary key of another table, such as `orders.user_id` pointing to `users.id`. Foreign keys keep references valid.

A join combines rows from two tables. An inner join returns only the rows that match in both tables. A left join returns all rows from the left table and fills `NULL` where the right table has no match. Joins can be slow on large tables without an index.

An index is a lookup structure that speeds up reads on one or more columns. It works like the index at the back of a book. Indexes speed up `SELECT` queries, but they slow down `INSERT`, `UPDATE`, and `DELETE`, because each write must also update the index. Index the columns you filter and join on, not every column.

## Transactions

A transaction groups several statements into one unit. It has four guarantees, called ACID: atomicity, consistency, isolation, and durability. Atomicity means all statements succeed or none of them do. If a transfer takes money from one account and adds it to another, both steps must happen. You start a transaction with `BEGIN`, and finish it with `COMMIT` to keep the changes or `ROLLBACK` to undo them.
