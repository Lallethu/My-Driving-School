function handleDatePicker() {
	const startDate = $('#id_start_date');
	const endDate = $('#id_end_date');

	const averageLessonDurationInMinutes = 15;
	const currentDateTime = new Date();
	const minDate = currentDateTime.toISOString().slice(0, 16);
	const maxDate = new Date(
		currentDateTime.setFullYear(currentDateTime.getFullYear() + 1)
	)
		.toISOString()
		.slice(0, 16);

	startDate.attr('min', minDate);
	startDate.attr('max', maxDate);
	endDate.attr('min', minDate);
	endDate.attr('max', maxDate);

	function validateDates() {
		const startVal = startDate.val();
		const endVal = endDate.val();

		if (startVal) {
			if (startVal < minDate) {
				startDate.val(minDate);
			} else if (startVal > maxDate) {
				startDate.val(maxDate);
			}
		}

		if (endVal) {
			if (endVal < minDate) {
				endDate.val(minDate);
			} else if (endVal > maxDate) {
				endDate.val(maxDate);
			} else if (startVal && endVal <= startVal) {
				const newEndDate = new Date(
					new Date(startVal).getTime() +
						averageLessonDurationInMinutes * 60000
				);
				if (newEndDate.toISOString().slice(0, 16) > maxDate) {
					endDate.val(maxDate);
				} else {
					endDate.val(newEndDate.toISOString().slice(0, 16));
				}
			}
		}
	}

	validateDates();
	startDate.on('change', validateDates);
	endDate.on('change', validateDates);
}

$(document).ready(handleDatePicker);

const formLessonAppointment = $('.form-appointment');

formLessonAppointment.on('submit', function (e) {
	e.preventDefault();
	const startDate = $('#id_start_date').val();
	const endDate = $('#id_end_date').val();
	if (startDate && endDate && startDate < endDate) {
		formLessonAppointment.off('submit').submit();
	} else {
		alert('Invalid date range');
	}

	formLessonAppointment.off('submit').submit();
});

const burgerMenu = document.querySelector('#burger');

burgerMenu.addEventListener('click', () => {
	const nav = document.querySelector('#main');
	nav.classList.toggle('active');
	burgerMenu.classList.toggle('opened');
});

const tables = document.querySelectorAll('.table-draggable');

tables.forEach((table) => {
	const cols = table.querySelectorAll('th');
	cols.forEach((col) => {
		col.addEventListener('mousedown', (e) => {
			let colIndex = Array.from(cols).indexOf(col);
			let startX = e.pageX;
			let startWidth = col.offsetWidth;
			let tableWidth = table.offsetWidth;
			let tableCols = table.querySelectorAll('th, td');

			const mouseMoveHandler = (e) => {
				let newWidth = startWidth + e.pageX - startX;
				let newTableWidth = tableWidth + e.pageX - startX;
				col.style.width = `${newWidth}px`;
				tableCols.forEach((col, i) => {
					if (i === colIndex) {
						col.style.width = `${newWidth}px`;
					} else {
						col.style.width = `${
							col.offsetWidth +
							((e.pageX - startX) * col.offsetWidth) / tableWidth
						}px`;
					}
				});
			};

			const mouseUpHandler = () => {
				document.removeEventListener('mousemove', mouseMoveHandler);
				document.removeEventListener('mouseup', mouseUpHandler);
			};

			document.addEventListener('mousemove', mouseMoveHandler);
			document.addEventListener('mouseup', mouseUpHandler);
		});

		col.addEventListener('dblclick', () => {
			const tableCols = table.querySelectorAll('th, td');
			tableCols.forEach((col) => {
				col.style.width = 'auto';
			});
		});
	});
});

const slugInput = document.querySelector('#id_slug');
const formPosts = document.querySelector('.form-create-post');

if (!formPosts) {
} else {
	function generateSlug(e) {
		e.preventDefault();
		const title = document.querySelector('#id_title').value;

		const slug = title
			.toLowerCase()
			.replace(/ /g, '-')
			.replace(/[^a-z0-9-]/g, '');
		slugInput.value = slug;

    formPosts.submit();
	}

	formPosts.addEventListener('submit', generateSlug);
  console.log('formPosts', formPosts);
}
