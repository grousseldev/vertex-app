interface PaginationProps {
    page: number
    pageCount: number
    onChange: (page: number) => void
}

export function Pagination(props: PaginationProps) {
    return <div className="flex items-center justify-between">
        <button className="rounded-lg border border-stone-300 px-3 py-1.5 text-sm font-medium hover:bg-stone-100 disabled:pointer-events-none disabled:opacity-40 dark:border-stone-700 dark:hover:bg-stone-800" disabled={props.page < 2} onClick={() => props.onChange(props.page - 1)}>Précédent</button>
        <span className="text-sm text-stone-500 dark:text-stone-400">Page {props.page} sur {props.pageCount}</span>
        <button className="rounded-lg border border-stone-300 px-3 py-1.5 text-sm font-medium hover:bg-stone-100 disabled:pointer-events-none disabled:opacity-40 dark:border-stone-700 dark:hover:bg-stone-800" disabled={props.page === props.pageCount} onClick={() => props.onChange(props.page + 1)}>Suivant</button>
    </div>
}
