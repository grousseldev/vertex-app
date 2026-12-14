interface PaginationProps {
    page: number
    pageCount: number
    onChange: (page: number) => void
}

export function Pagination(props: PaginationProps) {
    return <div>
        <button disabled={props.page < 2} onClick={() => props.onChange(props.page - 1)}>Précédent</button>
        <span>Page {props.page} sur {props.pageCount}</span>
        <button disabled={props.page === props.pageCount} onClick={() => props.onChange(props.page + 1)}>Suivant</button>
    </div>
}