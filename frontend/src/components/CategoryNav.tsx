import { connection } from "next/server";

import CategoryLinks from "@/components/CategoryLinks";
import { getCategories } from "@/services/articleService";


export default async function CategoryNav() {
    // Read at request time: the API is not available during the build.
    await connection();

    // The header must survive an API failure; the page reports the error.
    const categories = await getCategories().catch(() => []);

    return <CategoryLinks categories={categories} />;
}
