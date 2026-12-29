"use client";


import Link from "next/link";
import { usePathname, useSearchParams } from "next/navigation";

import { toListQuery } from "@/lib/listQuery";


interface CategoryLinksProps {
    categories: string[];
}


export default function CategoryLinks({
    categories,
}: CategoryLinksProps) {
    const pathname = usePathname();
    const searchParams = useSearchParams();

    const search = searchParams.get("search") ?? undefined;
    const selected =
        pathname === "/" ? (searchParams.get("category") ?? "") : null;

    const links = [
        { label: "All", value: "" },
        ...categories.map((category) => ({
            label: category,
            value: category,
        })),
    ];

    return (
        <nav className="category-nav" aria-label="Categories">
            <ul>
                {links.map(({ label, value }) => (
                    <li key={label}>
                        <Link
                            href={`/${toListQuery({ category: value, search })}`}
                            aria-current={
                                selected === value ? "page" : undefined
                            }
                        >
                            {label}
                        </Link>
                    </li>
                ))}
            </ul>
        </nav>
    );
}
