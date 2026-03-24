import asyncpg
from config import config
class Database:
    def __init__(self):
        self.pool = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database=config.DB_NAME,
            host=config.DB_HOST,
            port=config.DB_PORT
        )

    async def close(self):
        if self.pool:
            await self.pool.close()

    async def add_user(self, telegram_id, name, surename, age, phone, role="user"):
        query = """
        INSERT INTO users (telegram_id, name, surename, age, phone, role)
        VALUES ($1, $2, $3, $4, $5, $6)
        """
        await self.pool.execute(
            query, telegram_id, name, surename, int(age), phone, role
        )
    async def is_user_exists(self, telegram_id: int) -> bool:
        query = """
        SELECT EXISTS (
        SELECT 1 FROM users WHERE telegram_id = $1
        );
        """
        return await self.pool.fetchval(query, telegram_id)
    

    async def user_profile(self,telegram_id):
        query="""
        select name, surename, age, phone, role
        from users
        where telegram_id=$1;
        """
        return await self.pool.fetchrow(query,telegram_id)
    
    async def get_user_role(self, telegram_id):
        query = "SELECT role FROM users WHERE telegram_id=$1"
        return await self.pool.fetchval(query, telegram_id)
    
    async def get_users(self):
        query = "SELECT telegram_id, name, role FROM users ORDER BY id"
        return await self.pool.fetch(query)
    
    async def get_users_telegram_id(self):
        query = "SELECT telegram_id FROM users ORDER BY id"
        return await self.pool.fetch(query)
    
    async def set_user_role(self, telegram_id, role):
        query = "UPDATE users SET role=$1 WHERE telegram_id=$2"
        await self.pool.execute(query, role, telegram_id)
    
    async def get_user_id(self,telegram_id):
        query="select id from users where telegram_id=$1;"
        return await self.pool.fetchval(query,telegram_id)

    #Products

    async def get_products(self):
        query = "SELECT * FROM products WHERE is_active=TRUE"
        return await self.pool.fetch(query)
    
    async def add_product(self,name,price,description):
        query=""" INSERT INTO products(name,price,description) VALUES($1,$2,$3)"""
        await self.pool.execute(query,name,int(price),description)
    
    async def delete_product(self,product_id):
        query="""
        delete from products where id=$1;
        """
        await self.pool.execute(query,product_id)
    
    async def update_product(self,name,price,description,product_id):
        query="""
        update products set name=$1,price=$2,description=$3 where id=$4;
        """
        await self.pool.execute(query,name,int(price),description,product_id)

    async def get_product(self, product_id):
        query = """
        SELECT id, name, price, description
        FROM products
        WHERE id=$1
        """
        return await self.pool.fetchrow(query, product_id)
    
    #orders


    async def get_or_create_cart(self, user_id):

        order = await self.pool.fetchrow(
            """
            SELECT * FROM orders
            WHERE user_id=$1 AND order_status='cart'
            """,
            user_id
        )

        if order:
            return order["id"]

        order = await self.pool.fetchrow(
            """
            INSERT INTO orders(user_id)
            VALUES($1)
            RETURNING id
            """,
            user_id
        )

        return order["id"]
    
    async def add_product_to_cart(self, user_id, product_id):

        order_id = await self.get_or_create_cart(user_id)

        await self.pool.execute(
            """
            INSERT INTO order_items(order_id, product_id)
            VALUES($1,$2)
            """,
            order_id,
            product_id
        )
    
    async def get_cart_products(self, user_id):

        return await self.pool.fetch(
            """
            SELECT p.id, p.name, p.price, COUNT(oi.id) AS qty
            FROM order_items oi
            JOIN orders o ON oi.order_id=o.id
            JOIN products p ON oi.product_id=p.id
            WHERE o.user_id=$1 AND o.order_status='cart'
            GROUP BY p.id, p.name, p.price
            ORDER BY p.name
            """,
            user_id
        )

    
    async def remove_one_product(self, user_id, product_id):

        await self.pool.execute(
            """
            DELETE FROM order_items
            WHERE id = (
                SELECT oi.id
                FROM order_items oi
                JOIN orders o ON oi.order_id=o.id
                WHERE o.user_id=$1
                AND o.order_status='cart'
                AND oi.product_id=$2
                LIMIT 1
            )
            """,
            user_id,
            product_id
        )
    
    async def get_cart_with_total(self, user_id):

        products = await self.pool.fetch(
            """
            SELECT p.id, p.name, p.price, COUNT(oi.id) AS qty
            FROM order_items oi
            JOIN orders o ON oi.order_id=o.id
            JOIN products p ON oi.product_id=p.id
            WHERE o.user_id=$1 AND o.order_status='cart'
            GROUP BY p.id, p.name, p.price
            ORDER BY p.name
            """,
            user_id
        )

        total = await self.pool.fetchval(
            """
            SELECT SUM(p.price)
            FROM order_items oi
            JOIN orders o ON oi.order_id=o.id
            JOIN products p ON oi.product_id=p.id
            WHERE o.user_id=$1 AND o.order_status='cart'
            """,
            user_id
        )

        return products, total or 0

    async def confirm_order(self, user_id, status="ordered"):
        return await self.pool.fetchval(
            """
            UPDATE orders
            SET order_status=$1
            WHERE user_id=$2 AND order_status='cart'
            RETURNING id
            """,
            status,
            user_id,
        )

    async def get_user_orders(self, user_id):
        return await self.pool.fetch(
            """
            SELECT
                o.id,
                o.order_status,
                COALESCE(SUM(p.price), 0) AS total,
                COUNT(oi.id) AS items_count,
                COALESCE((
                    SELECT string_agg(s.name || ' x' || s.cnt, ', ' ORDER BY s.name)
                    FROM (
                        SELECT p2.name, COUNT(*) AS cnt
                        FROM order_items oi2
                        JOIN products p2 ON oi2.product_id=p2.id
                        WHERE oi2.order_id=o.id
                        GROUP BY p2.name
                    ) s
                ), '') AS item_names
            FROM orders o
            LEFT JOIN order_items oi ON oi.order_id=o.id
            LEFT JOIN products p ON oi.product_id=p.id
            WHERE o.user_id=$1 AND o.order_status!='cart'
            GROUP BY o.id, o.order_status
            ORDER BY o.id DESC
            """,
            user_id,
        )

    async def clear_user_orders(self, user_id):
        await self.pool.execute(
            """
            DELETE FROM order_items
            WHERE order_id IN (
                SELECT id
                FROM orders
                WHERE user_id=$1 AND order_status!='cart'
            )
            """,
            user_id
        )
        await self.pool.execute(
            """
            DELETE FROM orders
            WHERE user_id=$1 AND order_status!='cart'
            """,
            user_id
        )

    async def set_order_status(self, order_id, status):
        await self.pool.execute(
            """
            UPDATE orders
            SET order_status=$1
            WHERE id=$2
            """,
            status,
            order_id
        )

    async def get_order_items(self, order_id):
        return await self.pool.fetch(
            """
            SELECT p.name, p.price, COUNT(oi.id) AS qty
            FROM order_items oi
            JOIN products p ON oi.product_id=p.id
            WHERE oi.order_id=$1
            GROUP BY p.name, p.price
            ORDER BY p.name
            """,
            order_id
        )

    async def get_order_total(self, order_id):
        return await self.pool.fetchval(
            """
            SELECT COALESCE(SUM(p.price), 0)
            FROM order_items oi
            JOIN products p ON oi.product_id=p.id
            WHERE oi.order_id=$1
            """,
            order_id
        )

    async def get_admins_telegram_id(self):
        return await self.pool.fetch(
            """
            SELECT telegram_id
            FROM users
            WHERE LOWER(role) = 'admin'
            """
        )
    
